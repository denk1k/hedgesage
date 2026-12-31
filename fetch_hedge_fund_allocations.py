'''
13F filings from SEC EDGAR, turned into portfolio weights.

  sec/allocations/{cik}.csv                    latest filing of each fund, shown on the site
  sec/past_allocations/{cik}/{report}.csv      every filing, used by the backtests
  sec/cusip_conversion_table.json              CUSIP -> ticker cache
'''
import functools
import glob
import json
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import pandas as pd
import requests

# The SEC asks automated clients to identify themselves in the User-Agent.
SEC_HEADERS = {'User-Agent': os.environ.get('SEC_USER_AGENT', 'denk1k no@gmail.com')}
# The SEC blocks an address for about 10 minutes above 10 requests per second.
SEC_MIN_INTERVAL = 0.14
# 13F values are in thousands of dollars in filings made before this date and in dollars since.
WHOLE_DOLLARS_SINCE = '2023-01-03'
UNMAPPED = (None, '', 'N/A', 'Error')

TOP_FUNDS_PATH = './top_funds.json'
ALLOCATIONS_DIR = './sec/allocations'
PAST_ALLOCATIONS_DIR = './sec/past_allocations'
CUSIP_TABLE_PATH = './sec/cusip_conversion_table.json'
COLUMNS = ['ticker', 'nameOfIssuer', 'cusip', 'value', 'shares', 'allocation_percent']

_sec_lock = threading.Lock()
_sec_last_request = 0.0
_fmp_refused = False


def sec_get(url, tries=4):
    '''GET from sec.gov: throttled across threads, with a timeout and retries.'''
    global _sec_last_request
    error = None
    for attempt in range(tries):
        with _sec_lock:
            time.sleep(max(0.0, _sec_last_request + SEC_MIN_INTERVAL - time.monotonic()))
            _sec_last_request = time.monotonic()
        try:
            response = requests.get(url, headers=SEC_HEADERS, timeout=30)
            if response.status_code != 429 and response.status_code < 500:
                response.raise_for_status()
                return response
            error = f'HTTP {response.status_code}'
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            error = type(e).__name__
        if attempt < tries - 1:
            time.sleep(5 * 3 ** attempt)
    raise requests.exceptions.RequestException(f'{error} from {url} after {tries} tries')


def update_fund_data(cik, new_data):
    try:
        with open(TOP_FUNDS_PATH, 'r') as f:
            all_funds = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        all_funds = {}

    cik = cik.zfill(10)
    if cik in all_funds:
        all_funds[cik].update(new_data)
    else:
        all_funds[cik] = new_data

    with open(TOP_FUNDS_PATH, 'w') as f:
        json.dump(all_funds, f, indent=4)


# --- CUSIP -> ticker -------------------------------------------------------------------

def normalize_cusip(cusip):
    '''Filers type CUSIPs in lower case, with stray spaces, or lose the leading zeros in Excel.'''
    return re.sub(r'[^0-9A-Z*@#]', '', str(cusip or '').upper()).zfill(9)


def clean_ticker(ticker):
    '''OpenFIGI labels some foreign listings with their currency, e.g. XLNXEUR for XLNX.'''
    if ticker in UNMAPPED:
        return 'N/A'
    match = re.fullmatch(r'([A-Z0-9]{3,5})(USD|EUR|GBP|GBX|CHF)', ticker)
    return match.group(1) if match else ticker


@functools.lru_cache(maxsize=1)
def _read_cusip_table(path, modified):
    with open(path, 'r') as f:
        stored = json.load(f)
    table = {}
    for cusip, ticker in stored.items():
        cusip = normalize_cusip(cusip)
        if table.get(cusip, 'N/A') == 'N/A':
            table[cusip] = clean_ticker(ticker)
    return table


def load_cusip_ct():
    if not os.path.exists(CUSIP_TABLE_PATH):
        return {}
    path = os.path.abspath(CUSIP_TABLE_PATH)
    return dict(_read_cusip_table(path, os.stat(path).st_mtime_ns))


def save_cusip_ct(data):
    os.makedirs(os.path.dirname(CUSIP_TABLE_PATH), exist_ok=True)
    with open(CUSIP_TABLE_PATH + '.tmp', 'w') as f:
        json.dump(data, f, indent=4)
    os.replace(CUSIP_TABLE_PATH + '.tmp', CUSIP_TABLE_PATH)


def _ask_openfigi(cusips, us_only, tries=5):
    '''{cusip: ticker or None}. Returns only what was answered, so failures are asked again next time.'''
    answers = {}
    for i in range(0, len(cusips), 10):  # 10 per request is the limit without an API key
        batch = cusips[i:i + 10]
        jobs = [{
            # Companies incorporated abroad (CRH, Accenture, ...) have CINS numbers, which start with a letter.
            'idType': 'ID_CINS' if cusip[0].isalpha() else 'ID_CUSIP', 'idValue': cusip,
            **({'exchCode': 'US'} if us_only else {}),
        } for cusip in batch]
        for attempt in range(tries):
            try:
                response = requests.post('https://api.openfigi.com/v3/mapping', json=jobs, timeout=30)
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
                time.sleep(5 * (attempt + 1))
                continue
            wait = float(response.headers.get('ratelimit-reset') or 60)
            if response.status_code == 429:
                time.sleep(wait + 1)
                continue
            if not response.ok:
                print(f'OpenFIGI answered HTTP {response.status_code} for {len(batch)} CUSIPs, skipping them')
                break
            for cusip, result in zip(batch, response.json()):
                listings = result.get('data') or []
                answers[cusip] = listings[0].get('ticker') if listings else None
            if response.headers.get('ratelimit-remaining') == '0':
                time.sleep(wait + 1)
            break
    return answers


def fetch_cusip_on_fmp(cusip):
    '''Ticker, 'N/A' if FMP does not know the CUSIP, or None if the request failed.'''
    global _fmp_refused
    api_key = os.environ.get('FMP_API_KEY')
    if not api_key or _fmp_refused:
        return None
    try:
        response = requests.get(f'https://financialmodelingprep.com/api/v3/cusip/{cusip}',
                                params={'apikey': api_key}, timeout=30)
        if response.status_code in (401, 402, 403, 429):
            print(f'FMP refused the request (HTTP {response.status_code}); not asking it again in this run.')
            _fmp_refused = True
            return None
        response.raise_for_status()
        data = response.json()
    except (requests.exceptions.RequestException, ValueError) as e:
        print(f'FMP lookup failed for CUSIP {cusip}: {type(e).__name__}')  # str(e) would print the API key
        return None
    if isinstance(data, list) and data and data[0].get('ticker'):
        return data[0]['ticker']
    return 'N/A'


def get_cusip_tickers(cusips_to_find, retry=()):
    '''Map CUSIPs to tickers, asking OpenFIGI about new ones and about any unmapped ones in retry.'''
    table = load_cusip_ct()
    wanted = list(dict.fromkeys(normalize_cusip(c) for c in cusips_to_find))
    retry = {normalize_cusip(c) for c in retry}
    ask = [c for c in wanted if c not in table or (c in retry and table[c] == 'N/A')]
    if not ask:
        return table

    print(f'Looking up {len(ask)} CUSIPs')
    answers = _ask_openfigi(ask, us_only=True)
    # Delisted companies, bonds and foreign listings have no US entry.
    answers.update(_ask_openfigi([c for c, ticker in answers.items() if not ticker], us_only=False))
    for cusip, ticker in answers.items():
        table[cusip] = clean_ticker(ticker)
    for cusip in ask:
        if table.get(cusip) == 'N/A':
            ticker = fetch_cusip_on_fmp(cusip)
            if ticker is None and (_fmp_refused or not os.environ.get('FMP_API_KEY')):
                break
            table[cusip] = clean_ticker(ticker)
    save_cusip_ct(table)
    return table


def refresh_tickers(cusips):
    '''Ask OpenFIGI again about securities whose ticker is no longer traded: companies change tickers.'''
    answers = _ask_openfigi([normalize_cusip(c) for c in cusips], us_only=True)
    save_cusip_ct(load_cusip_ct() | {cusip: clean_ticker(ticker) for cusip, ticker in answers.items() if ticker})


# --- Parsing filings -------------------------------------------------------------------

def parse_13f_text_holdings(content):
    '''Filings from before mid-2013 are plain text with fixed-width tables.'''
    text = content.decode('utf-8', errors='ignore')
    all_holdings = []
    for table in re.findall(r'<TABLE>([\s\S]*?)</TABLE>', text, re.IGNORECASE):
        lines = table.strip().split('\n')
        template_line_index = next((i for i, line in enumerate(lines) if line.strip().startswith('<S>')), -1)
        if template_line_index == -1:
            continue

        template_line = lines[template_line_index]
        col_starts = [template_line.find('<S>')] + [m.start() for m in re.finditer('<C>', template_line)]
        if len(col_starts) < 5:
            continue
        shares_end = col_starts[5] if len(col_starts) > 5 else None

        name_buffer = ''
        for line in lines[template_line_index + 1:]:
            line = line.rstrip()
            if not line.strip() or line.strip().startswith('<S>') or line.strip().startswith('---'):
                continue

            cusip = line[col_starts[2]:col_starts[3]].strip() if len(line) > col_starts[2] else ''
            if len(cusip) == 9 and cusip.isalnum():
                name_of_issuer = f'{name_buffer} {line[:col_starts[1]].strip()}'.strip()
                name_buffer = ''
                try:
                    value = float(line[col_starts[3]:col_starts[4]].strip().replace(',', '')) * 1000
                    shares = int(line[col_starts[4]:shares_end].strip().replace(',', ''))
                except ValueError:
                    continue
                all_holdings.append({'nameOfIssuer': name_of_issuer, 'cusip': cusip, 'value': value, 'shares': shares})
            else:
                name_buffer = f'{name_buffer} {line.strip()}'.strip()[-200:]
    return pd.DataFrame(all_holdings)


def _dollars_per_unit(holdings, filing_date):
    '''1000 for filings that report in thousands, 1 for filings that report in dollars.

    Some filers got the 2023 switch wrong, so a median share price that is impossible
    under the official unit wins over the date.
    '''
    stocks = holdings[(holdings['shares'] > 0) & (holdings['value'] > 0) & holdings['isShares']]
    price = (stocks['value'] / stocks['shares']).median()
    if filing_date >= WHOLE_DOLLARS_SINCE:
        return 1000 if price < 0.5 else 1
    return 1 if price > 3 else 1000


def parse_13f_xml_holdings(content, filing_date):
    '''Rows of the information table in dollars, without option positions.

    A put or call is reported at the value of the shares it refers to, so counting it as
    a holding would show a fund that is betting against a stock as owning it.
    '''
    rows = []
    for table in ET.fromstring(content).iter():
        if table.tag.rsplit('}', 1)[-1] != 'infoTable':
            continue
        field = {e.tag.rsplit('}', 1)[-1]: (e.text or '').strip() for e in table.iter()}
        try:
            rows.append({
                'nameOfIssuer': field['nameOfIssuer'], 'cusip': field['cusip'],
                'value': float(field['value'].replace(',', '')),
                'shares': int(float(field['sshPrnamt'].replace(',', ''))),
                'isOption': bool(field.get('putCall')),
                'isShares': field.get('sshPrnamtType', 'SH').upper() == 'SH',
            })
        except (KeyError, ValueError):
            continue
    holdings = pd.DataFrame(rows)
    if holdings.empty:
        return holdings
    holdings['value'] *= _dollars_per_unit(holdings, filing_date)
    return holdings[~holdings['isOption']].drop(columns=['isOption', 'isShares'])


def parse_13f_holdings(content, filing_date):
    if content.lstrip().startswith(b'<'):
        try:
            return parse_13f_xml_holdings(content, filing_date)
        except ET.ParseError:
            pass
    return parse_13f_text_holdings(content)


def build_allocations(holdings, tickers):
    '''One row per security with its share of the portfolio, largest first.

    Filers that manage money with others list the same security several times.
    '''
    holdings = holdings.assign(cusip=holdings['cusip'].map(normalize_cusip))
    merged = holdings.groupby('cusip', as_index=False, sort=False).agg(
        {'nameOfIssuer': 'first', 'value': 'sum', 'shares': 'sum'})
    merged['ticker'] = merged['cusip'].map(tickers).fillna('N/A')
    merged['allocation_percent'] = merged['value'] / merged['value'].sum() * 100
    return merged.sort_values('allocation_percent', ascending=False, kind='stable')[COLUMNS]


# --- Finding and storing filings -------------------------------------------------------

def list_13f_filings(cik, since=''):
    '''13F-HR filings of a fund, newest report first. A report that was filed twice appears once.'''
    base = 'https://data.sec.gov/submissions/'
    data = sec_get(f'{base}CIK{cik.zfill(10)}.json').json()
    blocks = [data['filings']['recent']]
    # "recent" stops at 1,000 filings, which for a large bank can be a few weeks.
    blocks += [sec_get(base + f['name']).json() for f in data['filings'].get('files', [])
               if f.get('filingTo', '9999') >= since]
    filings = {}
    for block in blocks:
        for i, form in enumerate(block['form']):
            if form != '13F-HR' or not block['reportDate'][i]:
                continue
            filing = {'reportDate': block['reportDate'][i], 'filingDate': block['filingDate'][i],
                      'accessionNumber': block['accessionNumber'][i]}
            known = filings.get(filing['reportDate'])
            if not known or filing['filingDate'] > known['filingDate']:
                filings[filing['reportDate']] = filing
    return [filings[report] for report in sorted(filings, reverse=True)]


def download_holdings(cik, filing):
    '''Fetch and parse the information table of one filing.'''
    accession = filing['accessionNumber']
    folder = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/"
    names = [item['name'] for item in sec_get(folder + 'index.json').json()['directory']['item']]
    tables = [n for n in names if n.lower().endswith('.xml') and n.lower() != 'primary_doc.xml']
    tables.sort(key=lambda n: not re.search(r'info.?table|holding', n.lower()))
    # Before 2013 the holdings are inside the complete submission text file.
    document = tables[0] if tables else f'{accession}.txt'
    return parse_13f_holdings(sec_get(folder + document).content, filing['filingDate'])


def past_allocation_path(cik, report_date):
    return os.path.join(PAST_ALLOCATIONS_DIR, cik.zfill(10), f'{report_date}.csv')


def stored_reports(cik):
    paths = glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, cik.zfill(10), '*.csv'))
    return sorted(os.path.basename(p)[:-4] for p in paths)


def store_filing(cik, filing, map_new_cusips=True):
    '''Download one filing into past_allocations. Returns False if it has no readable holdings.'''
    holdings = download_holdings(cik, filing)
    if holdings.empty:
        print(f"No holdings could be read from {filing['accessionNumber']} ({filing['reportDate']})")
        return False
    if map_new_cusips:
        large = holdings.loc[holdings['value'] > 0.005 * holdings['value'].sum(), 'cusip']
        tickers = get_cusip_tickers(holdings['cusip'].unique(), retry=large)
    else:
        tickers = load_cusip_ct()
    allocations = build_allocations(holdings, tickers).assign(**filing)
    path = past_allocation_path(cik, filing['reportDate'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # In one step, because a file that was only half written would count as stored from then on.
    allocations[COLUMNS + ['filingDate', 'reportDate', 'accessionNumber']].to_csv(path + '.tmp', index=False)
    os.replace(path + '.tmp', path)
    return True


def fetch_new_filings(cik, map_new_cusips=True):
    '''Store every report newer than the newest one on disk, however many quarters that is.'''
    stored = stored_reports(cik)
    newest = stored[-1] if stored else ''
    recently = (date.today() - timedelta(days=200)).isoformat()
    filings = list_13f_filings(cik, since=newest or recently)
    if not stored:
        if not filings or filings[0]['reportDate'] < recently:
            return []  # nothing but old filings that could not be read, so do not try them again every day
        filings = list_13f_filings(cik)  # a fund that was just added: load its whole history
        update_fund_data(cik, {'earliest_filing_date': filings[-1]['reportDate']})
    return [f['reportDate'] for f in reversed(filings)
            if f['reportDate'] > newest and store_filing(cik, f, map_new_cusips)]


def fetch_all_past_allocations(cik):
    '''Download the complete filing history of a fund, skipping reports that are already stored.'''
    filings = list_13f_filings(cik)
    if not filings:
        print(f'No 13F filings found for CIK {cik}')
        return
    update_fund_data(cik, {'earliest_filing_date': filings[-1]['reportDate']})
    stored = set(stored_reports(cik))
    for filing in reversed(filings):
        if filing['reportDate'] not in stored:
            try:
                store_filing(cik, filing)
            except requests.exceptions.RequestException as e:
                print(f"Skipping {filing['reportDate']}: {e}")


def publish_latest_allocations(cik):
    '''Refresh sec/allocations/{cik}.csv, the file behind the site, from the newest stored filing.'''
    stored = stored_reports(cik)
    if not stored:
        return None
    latest = pd.read_csv(past_allocation_path(cik, stored[-1]), dtype={'cusip': str}, keep_default_na=False)
    allocations = build_allocations(latest, load_cusip_ct())
    os.makedirs(ALLOCATIONS_DIR, exist_ok=True)
    allocations.to_csv(os.path.join(ALLOCATIONS_DIR, f'{cik.zfill(10)}.csv'), index=False)
    return stored[-1]


def generate_investment_allocations(cik):
    '''Fetch whatever a fund has filed since the last run. Returns the date of its newest report.'''
    cik = cik.zfill(10)
    fetch_new_filings(cik)
    return publish_latest_allocations(cik)


if __name__ == '__main__':
    print(generate_investment_allocations('0001067983'))  # Berkshire Hathaway

'''
13F filings from SEC EDGAR, turned into portfolio weights.

  sec/allocations/{cik}.csv                    latest filing of each fund, shown on the site
  sec/past_allocations/{cik}/{report}.csv      every report, used by the backtests
  sec/cusip_conversion_table.json              CUSIP -> ticker cache
  sec/filing_corrections.json                  filings with the wrong date or an unusable table
'''
import functools
import glob
import itertools
import json
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import pandas as pd
import requests

from text_filings import check_digit, is_cusip, plain_text, read_holdings, stated_total

# The SEC asks automated clients to identify themselves in the User-Agent.
SEC_HEADERS = {'User-Agent': os.environ.get('SEC_USER_AGENT', 'denk1k no@gmail.com')}
# The SEC blocks an address for about 10 minutes above 10 requests per second.
SEC_MIN_INTERVAL = 0.14
# 13F values are in thousands of dollars in filings made before this date and in dollars since.
WHOLE_DOLLARS_SINCE = '2023-01-03'
UNMAPPED = (None, '', 'N/A', 'Error')
# What the program of one fund printed, in thousands, for every value above 2 ** 31 dollars.
OVERFLOW = -2_147_483
# What normalize_cusip makes of a position without a code.
NO_CUSIP = '0' * 9
# What funds file if they hold nothing that they have to report.
NOTHING = {'nameOfIssuer': '0', 'cusip': NO_CUSIP, 'value': 0.0, 'shares': 0}
# Before this report, only a handful of funds filed electronically.
FIRST_REPORT = '1998-12-31'
# A fund that finds a mistake in its report files all of it again. That version is used if it came this soon.
# Later ones are not: until then, everybody who copied the fund had to go by the first version.
CORRECTED_WITHIN = timedelta(days=45)
# An amendment that is much smaller than the report corrects only some rows.
WHOLE_REPORT = 0.6
# The names of options: PUT - SPY 100 @ 505 EXP 04/19/2024, CALL 100 INTEL CORP, PUT/SPY(SFBQC), CALL MO JAN 40,
# TLT 10/15/2021 PUT 145, DELL INC -- CALL OPTION and APPLE INC CALL. But not OPTION CARE HEALTH, CALL-NET ENTERPRISES,
# NASD 100 COV CALL, HSBC HOLDINGS PLC 8% PFD CALL or the class A shares of Dreyer's, which were callable.
OPTION_NAME = re.compile(
    r'(PUT|CALL)S?\b.*(\bEXP\b|\d/\d)|(D )?(PUT|CALL)S?( 100 | ?- |/)|'
    r'(D )?(PUT|CALL) .*\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\b|'
    r'.*\b\d\d?/\d\d?/(\d\d){1,2} (PUT|CALL|P|C) ?\d|.*\b(PUT|CALL)S? (OP|OPT|OPTIONS?)$|'
    r'(?!.*(\bPFD?\b|\bPERP\b|%|\bCO?V(E?RE?D)? CALL|\bCOM A )).*[\s\d](PUT|CALL)S?$', re.I)
# The same in the title of the class: EQUITY CALL OPTION. But CALL LKD 41 is a note of a bank, and CALL ADDED says that
# the SEC's list has a new line.
OPTION_TITLE = re.compile(r'((LISTED|EQUITY) )?(PUT|CALL|OPTION)S?\b(?! LKD| ADDED)', re.I)
# The titles of options that are not marked as such: see _mark_options.
LISTED_OPTIONS = ('PUT', 'CALL', 'OPT')
# This many of them cannot be a mistake.
MANY_OPTIONS = 4
# What a "share" costs if the number is the one of the contracts, for 100 shares each: more dollars than this, and this
# many times more than most securities.
CONTRACT, TIMES_MORE = 1000, 20
# Some funds marked every one of their holdings as a put by mistake, or as a call. Nobody who reports at least this many
# holds nothing but options of the same kind.
ONLY_OPTIONS, SAME_KIND = 10, 0.95
# The SEC lets funds keep holdings secret for a while. Then an amendment adds them, and says so on its cover page.
KEPT_SECRET = re.compile(rb'isConfidentialOmitted>\s*(?:true|1|Y)', re.IGNORECASE)
ADDS_HOLDINGS = re.compile(r'AMENDMENTTYPE>\s*NEW|(?<![A-Z])X[^A-Z0-9]{0,12}ADDS?\s+NEW\s+HOLDING')
IS_RESTATEMENT = re.compile(r'(?<![A-Z])X[^A-Z0-9]{0,12}IS\s+A\s+RE-?STATE?MENT')
# For such positions, Fidelity first repeats the number of shares of the quarter before. The amendment then gives the
# new number, and not how many shares have to be added.
GIVES_NEW_NUMBERS = '0000315066'
# A report of so few bytes lists next to nothing. Norges Bank and a few hedge funds file one on time and keep
# everything secret for up to a year.
EMPTY_REPORT = 10_000
# The daily job looks this many days further back than its last run, because a filing can appear a little late.
MARGIN = timedelta(days=7)

TOP_FUNDS_PATH = './top_funds.json'
ALLOCATIONS_DIR = './sec/allocations'
PAST_ALLOCATIONS_DIR = './sec/past_allocations'
CUSIP_TABLE_PATH = './sec/cusip_conversion_table.json'
CORRECTIONS_PATH = './sec/filing_corrections.json'
COLUMNS = ['ticker', 'nameOfIssuer', 'cusip', 'value', 'shares', 'allocation_percent']
FILING_COLUMNS = ['filingDate', 'reportDate', 'accessionNumber']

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


def load_top_funds():
    with open(TOP_FUNDS_PATH, 'r') as f:
        return json.load(f)


def save_top_funds(funds):
    '''One line per fund, because the website loads this file.'''
    lines = (f'{json.dumps(cik)}: {json.dumps(fund)}' for cik, fund in funds.items())
    with open(TOP_FUNDS_PATH + '.tmp', 'w') as f:
        f.write('{\n' + ',\n'.join(lines) + '\n}\n')
    os.replace(TOP_FUNDS_PATH + '.tmp', TOP_FUNDS_PATH)


def update_fund_data(cik, new_data):
    funds = load_top_funds() if os.path.exists(TOP_FUNDS_PATH) else {}
    funds.setdefault(cik.zfill(10), {}).update(new_data)
    save_top_funds(funds)


@functools.lru_cache(maxsize=1)
def _read_other_ciks(path, modified):
    with open(path, 'r') as f:
        return {cik: fund['other_ciks'] for cik, fund in json.load(f).items() if 'other_ciks' in fund}


def other_ciks(cik):
    '''Other numbers of the same fund at the SEC. It gets a new one when it takes another legal form, for example.'''
    if not os.path.exists(TOP_FUNDS_PATH):
        return []
    path = os.path.abspath(TOP_FUNDS_PATH)
    return _read_other_ciks(path, os.stat(path).st_mtime_ns).get(cik.zfill(10), [])


# --- CUSIP -> ticker -------------------------------------------------------------------

def normalize_cusip(cusip):
    '''Filers type CUSIPs in lower case, with stray spaces, or lose the leading zeros in Excel. Some write the letters
    O and I, which no code has, instead of zeros and ones.'''
    code = re.sub(r'[^0-9A-Z*@#]', '', str(cusip or '').upper()).zfill(9)
    digits = code.replace('O', '0').replace('I', '1')
    return digits if digits != code and is_cusip(digits) and not is_cusip(code) else code


def complete_cusip(cusip, tickers):
    '''What a fund that leaves out the check digit means by 003783310: Apple, 037833100.

    Only if nobody knows the code with the zero in front but the other one. The check digit can fit both by chance:
    then the other one has to have a ticker.
    '''
    complete = cusip[1:9] + check_digit(cusip[1:9])
    missing = (cusip[0] == '0' and tickers.get(cusip, 'N/A') == 'N/A'
               and (tickers.get(complete, 'N/A') != 'N/A' or complete in tickers and check_digit(cusip) != cusip[8]))
    return complete if missing else cusip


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
    wanted = [c for c in dict.fromkeys(normalize_cusip(c) for c in cusips_to_find) if c != NO_CUSIP]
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

def _dollars_per_unit(holdings, filing_date):
    '''1000 for filings that report in thousands, 1 for filings that report in dollars. A few report in millions.

    Some filers got the 2023 switch wrong, so a median share price that is impossible
    under the official unit wins over the date.
    '''
    priced = holdings[(holdings['shares'] > 0) & (holdings['value'] > 0)]
    price = priced['value'] / priced['shares']
    # The code of a bond has a letter in its last part. It costs about 1 dollar per dollar of its face value, a share
    # about 30.
    bonds = ~priced['isShares'] | priced['cusip'].map(normalize_cusip).str[6:8].str.contains('[A-Z]')
    price = (price * 30 if bonds.all() else price[~bonds]).median()
    if filing_date >= WHOLE_DOLLARS_SINCE:
        return 1000 if price < 0.5 else 1
    return 1 if price > 3 else 1_000_000 if price < 0.0005 else 1000


def _is_sedol(code):
    '''002121954 is 2121954, the code of the Brazil Fund in London.'''
    return bool(re.fullmatch(r'00[02-7]\d{6}', code)) and sum(
        int(digit) * weight for digit, weight in zip(code[2:], (1, 3, 1, 7, 3, 9, 1))) % 10 == 0


def _has_option_code(code, table, completed=False):
    '''In the SEC's list of securities, a call has the code of the stock with 90 in the last part, and a put the one
    with 95, and the check digit is wrong then. A right one is a sign of a Canadian stock that was bought at home,
    unless we completed the code. And if no other code begins with the same characters, somebody made it up for a
    foreign stock.'''
    return code[6:8] in ('90', '95') and (completed or not is_cusip(code)) and not _is_sedol(code) and any(
        stock + check_digit(stock) in table for stock in (f'{code[:6]}{n:02}' for n in range(90)))


def _mark_options(rows, corrected=()):
    '''HRT and a few others do not mark their options, but take the lines of the calls and puts from the SEC's list.
    Their titles of the class say so. The older reports do not tell us the titles, so there it takes several codes.

    More funds took the wrong line for a stock. But options come in hundreds of shares, or the fund gives the number
    of contracts, and who marks some of them marks all. By chance, the line of the puts on BCE has the code of its
    stock in Toronto: 05534B950, with the right check digit. What is left are the stocks in corrected.
    rows: with values in dollars.
    '''
    table, perhaps, titles = load_cusip_ct(), {}, set()
    marks_them, in_contracts = any(row['isOption'] for row in rows), False
    expensive = max(CONTRACT, TIMES_MORE * pd.Series(
        [row['value'] / row['shares'] for row in rows if row['shares'] and row['value'] > 0], dtype=float).median())
    for row in rows:
        code, title, completed = normalize_cusip(row['cusip']), row.pop('title', '').upper(), row.pop('completed', False)
        if row['isOption'] or row['cusip'] in corrected:
            continue
        if title in LISTED_OPTIONS if title else _has_option_code(code, table, completed):
            perhaps.setdefault(code, []).append(row)
            if code[6:8] not in ('90', '95') or not is_cusip(code):
                titles.add(title)
        if code[6:8] in ('90', '95') and re.search('PUT|CALL|OPT', title) and (
                row['value'] > expensive * row['shares'] > 0):
            row['isOption'] = in_contracts = True
    unmarked = [row for same in perhaps.values() for row in same]
    in_hundreds = sum(row['shares'] % 100 == 0 for row in unmarked)
    sure = len(perhaps) >= MANY_OPTIONS or any(titles) and not marks_them
    if sure and 2 * in_hundreds > len(unmarked) or any(titles) and in_contracts:
        for row in unmarked:
            row['isOption'] = True
    return rows


def _stocks_and_bonds(rows, filing_date, whole_report=False, corrected=()):
    '''The holdings in dollars, without option positions.

    A put or call is reported at the value of the shares it refers to, so counting it as
    a holding would show a fund that is betting against a stock as owning it.
    '''
    if not rows:
        return pd.DataFrame()
    unit = _dollars_per_unit(pd.DataFrame(rows), filing_date)
    kinds = pd.Series([row.pop('putCall', '') for row in rows])
    by_mistake = whole_report and len(rows) >= ONLY_OPTIONS and all(row['isOption'] for row in rows) and (
        kinds.value_counts(normalize=True).iloc[0] > SAME_KIND)
    holdings = pd.DataFrame(_mark_options([{**row, 'value': row['value'] * unit} for row in rows], corrected))
    return (holdings if by_mistake else holdings[~holdings['isOption']]).drop(columns=['isOption', 'isShares'])


def parse_13f_xml_holdings(content, total=None):
    '''Rows of the information table, as filed. total: the value of all of them, from the cover page.

    PNC lists many positions twice, as decided by it and another manager and again as decided by others, but counts
    them once. At other funds, two such rows are two positions with the same numbers, and both count.
    '''
    rows, decided_by = [], {}
    for table in ET.fromstring(content).iter():
        if table.tag.rsplit('}', 1)[-1] != 'infoTable':
            continue
        field = {e.tag.rsplit('}', 1)[-1]: (e.text or '').strip() for e in table.iter()}
        position = tuple(field.get(k) for k in ('cusip', 'value', 'sshPrnamt', 'putCall', 'Sole', 'Shared', 'None'))
        discretion = field.get('investmentDiscretion')
        title = field.get('titleOfClass', '')
        try:
            rows.append({
                'nameOfIssuer': field['nameOfIssuer'], 'cusip': field['cusip'], 'title': title,
                'value': float(field['value'].replace(',', '')),
                'shares': int(float(field['sshPrnamt'].replace(',', ''))),
                'putCall': field.get('putCall', '').upper(),
                'isOption': bool(field.get('putCall') or OPTION_NAME.match(field['nameOfIssuer']) or
                                 OPTION_TITLE.match(title) and title.upper() not in LISTED_OPTIONS),
                'isShares': field.get('sshPrnamtType', 'SH').upper() == 'SH',
                'again': decided_by.setdefault(position, discretion) != discretion,
            })
        except (KeyError, ValueError):
            continue
    all_count = total and abs(sum(row['value'] for row in rows) / total - 1) < 0.001
    return [row for row in rows if not row.pop('again') or all_count]


def _code_from_excel(number, table):
    '''Excel takes the code 87612E106 for a number and shows 8.76E+110. Often only one known code looks like that, or
    only one that has a ticker.'''
    places = len(number.split('E')[0]) - 2
    codes = [code for code in table if re.fullmatch(r'\d{5}E\d{3}', code) and f'{float(code):.{places}E}' == number]
    with_ticker = [code for code in codes if table[code] != 'N/A']
    return next((some[0] for some in (codes, with_ticker) if len(some) == 1), '')


def parse_13f_text_holdings(content):
    '''Filings from before mid-2013 are plain text, and every filer laid out the table differently.'''
    # A value or a number of shares below zero belongs to a short position.
    rows = [row for row in read_holdings(content)
            if ((row['value'] or 0) > 0 or row['value'] == OVERFLOW) and (row['shares'] or 0) >= 0]
    prices = {row['cusip']: row['value'] / row['shares'] for row in rows if row['value'] > 0 and row['shares']}
    known = load_cusip_ct()
    for row in rows:
        if 'E+' in row['cusip']:
            row['cusip'] = _code_from_excel(row['cusip'], known)
        if row['value'] == OVERFLOW:
            row['value'] = prices.get(row['cusip'], 0) * row['shares']
    return [{
        'nameOfIssuer': row['nameOfIssuer'], 'cusip': row['cusip'], 'value': row['value'],
        'shares': row['shares'] or 0, 'isShares': row['isShares'], 'completed': row.get('completed', False),
        'isOption': bool(row['isOption'] or OPTION_NAME.match(row['nameOfIssuer'])),
    } for row in rows]


def parse_13f_holdings(content, filing_date, whole_report=False, corrected=()):
    '''The holdings in a filing. Without columns if none can be read, and without rows if the fund keeps them secret.'''
    # A filing that is loaded as one text file can still have its table in XML.
    table = re.search(rb'<((?:\w+:)?)informationTable[\s\S]*</\1informationTable>', content)
    if table:
        total = re.search(rb'tableValueTotal>\s*([\d,]+)', content)
        total = total and float(total[1].replace(b',', b'') or 0)
        try:
            rows = parse_13f_xml_holdings(table[0], total)
        except ET.ParseError:
            table = None
    if not table:
        rows = parse_13f_text_holdings(content)
    holdings = _stocks_and_bonds(rows, filing_date, whole_report, corrected)
    if holdings.empty:
        if not (rows and whole_report and (table or _add_up_to_the_total(rows, content))):
            return pd.DataFrame()
        holdings = pd.DataFrame([NOTHING])  # nothing but options, so the fund has sold all its stocks
    secret = not holdings['value'].any() and KEPT_SECRET.search(content)
    return holdings[:0] if secret else holdings


def _add_up_to_the_total(rows, content):
    '''Did the reader find all positions of a report in plain text? The total on its cover page can be in any unit.'''
    total, found = stated_total(plain_text(content)) or 0, sum(row['value'] for row in rows)
    return any(abs(found * unit - total) < 0.03 * total for unit in (1, 1000, 0.001))


def build_allocations(holdings, tickers, apart=()):
    '''One row per security with its share of the portfolio, largest first.

    Filers that manage money with others list the same security several times.
    apart: rows that differ in these columns are not added up.
    '''
    holdings = holdings.assign(cusip=[complete_cusip(normalize_cusip(c), tickers) for c in holdings['cusip']])
    merged = holdings.groupby(['cusip', *apart], as_index=False, sort=False).agg(
        {'nameOfIssuer': 'first', 'value': 'sum', 'shares': 'sum'})
    merged['ticker'] = [tickers.get(cusip, 'N/A') for cusip in merged['cusip']]
    merged['allocation_percent'] = merged['value'] / merged['value'].sum() * 100
    return merged.sort_values('allocation_percent', ascending=False, kind='stable')[[*COLUMNS, *apart]]


# --- Finding and storing filings -------------------------------------------------------

def _corrections():
    '''{accession number: {'reportDate': the right one, or None to ignore the filing, 'amendment': ..., 'reason': ...}}

    amendment: what it does, if its cover page is wrong about that. It 'adds' holdings, replaces the 'rows' that it
    lists, or replaces 'all'.
    rows: {name or code in the filing: what is wrong there, for example {'cusip': the right one}}.
    '''
    if not os.path.exists(CORRECTIONS_PATH):
        return {}
    with open(CORRECTIONS_PATH, 'r') as f:
        return json.load(f)


def _quarter_end(report_date, filing_date):
    '''Before 2013, some funds gave the last trading day or the day they wrote a report as its date.'''
    day = pd.Timestamp(report_date)
    end = min(day - pd.offsets.QuarterEnd(1), day + pd.offsets.QuarterEnd(0), key=lambda end: abs(end - day))
    if abs(end - day) > pd.Timedelta(days=10):
        end = pd.Timestamp(filing_date) - pd.offsets.QuarterEnd(1)
    return end.strftime('%Y-%m-%d')


def _list_13f_reports(cik, since):
    base = 'https://data.sec.gov/submissions/'
    data = sec_get(f'{base}CIK{cik.zfill(10)}.json').json()
    blocks = [data['filings']['recent']]
    # "recent" stops at 1,000 filings, which for a large bank can be a few weeks.
    blocks += [sec_get(base + f['name']).json() for f in data['filings'].get('files', [])
               if f.get('filingTo', '9999') >= since]
    corrections = _corrections()
    reports = {}
    for block in blocks:
        for i, form in enumerate(block['form']):
            if form not in ('13F-HR', '13F-HR/A') or not block['reportDate'][i]:
                continue
            filing = {'cik': cik, 'form': form, 'filingDate': block['filingDate'][i], 'size': block['size'][i],
                      'accessionNumber': block['accessionNumber'][i]}
            correction = corrections.get(filing['accessionNumber'], {})
            report = correction.get('reportDate', _quarter_end(block['reportDate'][i], filing['filingDate']))
            if report and report >= FIRST_REPORT:
                reports.setdefault(report, []).append(
                    {'amendment': correction.get('amendment'), 'rows': correction.get('rows', {}), **filing})
    for versions in reports.values():
        versions.sort(key=lambda f: (f['filingDate'], f['form'], f['accessionNumber']))
    return reports


def list_13f_reports(cik, since=''):
    '''{report date: every 13F filing for that quarter, oldest first}, from the blocks of the list that go on
    after since. If a fund filed a report under two of its numbers, the one under which we know it counts, unless it
    came much later than the other: some funds filed the last years again when they got a new number.'''
    reports = _list_13f_reports(cik, since)
    for other in other_ciks(cik):
        for report, versions in _list_13f_reports(other, since).items():
            filed = [date.fromisoformat(v[0]['filingDate']) for v in (versions, reports.get(report, versions))]
            if report not in reports or filed[1] - filed[0] > CORRECTED_WITHIN:
                reports[report] = versions
    return reports


def download_holdings(filing):
    '''The holdings in one filing, and what they do to an earlier version of the report: see _corrections.'''
    # The complete text of a filing: the cover page and the holdings, which are XML since mid-2013.
    content = sec_get('https://www.sec.gov/Archives/edgar/data/'
                      f"{int(filing['cik'])}/{filing['accessionNumber']}.txt").content
    cover = re.sub(r'<(?!/?(?:\w+:)?AMENDMENTTYPE)[^>]*>|&NBSP;|&#160;|\xa0', ' ',
                   content[:60_000].decode('utf-8', errors='ignore').upper())
    says = 'adds' if ADDS_HOLDINGS.search(cover) and not IS_RESTATEMENT.search(cover) else 'all'
    holdings = parse_13f_holdings(content, filing['filingDate'], filing['form'] == '13F-HR', filing['rows'])
    for name_or_code, right in filing['rows'].items():
        wrong = holdings[['nameOfIssuer', 'cusip']].eq(name_or_code).any(axis=1)
        holdings.loc[wrong, list(right)] = list(right.values())
    return holdings, filing['amendment'] or says


def _lists_everything_again(rows, report):
    '''Some amendments say that they only add holdings, but are a new version of the whole report: they repeat nearly
    all of its securities, or many of them with about the same number of shares.'''
    shares, before = rows.set_index('cusip')['shares'], report.groupby('cusip')['shares'].sum()
    both = shares.index.intersection(before.index)
    same = shares[both].between(before[both] / 1.5, before[both] * 1.5).sum()
    return len(both) > 0.9 * len(before) or 2 * len(shares) > len(before) and same > 0.2 * len(shares)


def combine_versions(versions):
    '''The holdings of a report that was filed in several versions, oldest first. Each row has the date and the
    accession number of its filing.

    The first version with holdings counts, or the last complete correction of it that came soon, and everything
    that was added later. None if nothing can be read, or if all holdings are still secret.
    '''
    empty = min(EMPTY_REPORT, max(v['size'] for v in versions) / 5)
    versions = list(itertools.dropwhile(lambda v: v['size'] <= empty, versions))
    deadline = (date.fromisoformat(versions[0]['filingDate']) + CORRECTED_WITHIN).isoformat()
    report = None
    for filing in versions:
        corrects = filing['filingDate'] <= deadline and filing['size'] >= WHOLE_REPORT * versions[0]['size']
        if not corrects and filing['form'] != '13F-HR/A':
            continue
        holdings, amendment = download_holdings(filing)
        if not len(holdings.columns):
            print(f"No holdings could be read from {filing['accessionNumber']}")
            continue
        rows = build_allocations(holdings, {}).assign(**{key: filing[key] for key in ('filingDate', 'accessionNumber')})
        if report is not None and amendment == 'rows':
            report = pd.concat([report[~report['cusip'].isin(rows['cusip'])], rows], ignore_index=True)
        elif report is not None and amendment == 'adds' and not _lists_everything_again(rows, report):
            known = set(zip(report['cusip'], report['shares']))  # a few funds file the same addition twice
            rows = rows[[row not in known for row in zip(rows['cusip'], rows['shares'])]]
            if filing['cik'].zfill(10) == GIVES_NEW_NUMBERS:
                more = rows['shares'] - rows['cusip'].map(report.groupby('cusip')['shares'].sum()).fillna(0)
                rows = rows.assign(value=rows['value'] * more / rows['shares'], shares=more)[more > 0]
            report = pd.concat([report, rows], ignore_index=True)
        elif corrects and (report is None or len(rows)):
            report = rows
    return report if report is not None and len(report) else None


def past_allocation_path(cik, report_date):
    return os.path.join(PAST_ALLOCATIONS_DIR, cik.zfill(10), f'{report_date}.csv')


def stored_reports(cik):
    paths = glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, cik.zfill(10), '*.csv'))
    return sorted(os.path.basename(p)[:-4] for p in paths)


def _stored_filings(cik, report_date):
    '''The accession numbers of the filings that a stored report comes from.'''
    path = past_allocation_path(cik, report_date)
    return set(pd.read_csv(path, usecols=['accessionNumber'])['accessionNumber']) if os.path.exists(path) else set()


def store_report(cik, report_date, versions, map_new_cusips=True):
    '''Download one report into past_allocations. Returns False if there is nothing new that can be read.'''
    holdings = combine_versions(versions)
    if holdings is None or set(holdings['accessionNumber']) == _stored_filings(cik, report_date):
        return False
    if map_new_cusips:
        large = holdings.loc[holdings['value'] > 0.005 * holdings['value'].sum(), 'cusip']
        tickers = get_cusip_tickers(holdings['cusip'].unique(), retry=large)
    else:
        tickers = load_cusip_ct()
    allocations = build_allocations(holdings.assign(reportDate=report_date), tickers, apart=FILING_COLUMNS)
    path = past_allocation_path(cik, report_date)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # In one step, because a file that was only half written would count as stored from then on.
    allocations.to_csv(path + '.tmp', index=False)
    os.replace(path + '.tmp', path)
    return True


def fetch_new_filings(cik, last_check='', map_new_cusips=True):
    '''Store every report newer than the newest one on disk, however many quarters that is, and the older ones again
    for which the fund has filed something since the last check. Returns the dates of the reports that changed.'''
    stored = stored_reports(cik)
    newest = stored[-1] if stored else ''
    recently = (date.today() - timedelta(days=200)).isoformat()
    reports = list_13f_reports(cik, since=newest or recently)
    if not stored:
        if not reports or max(reports) < recently:
            return []  # nothing but old filings that could not be read, so do not try them again every day
        reports = list_13f_reports(cik)  # a fund that was just added: load its whole history
        update_fund_data(cik, {'earliest_filing_date': min(reports)})
    since = (date.fromisoformat(last_check) - MARGIN).isoformat() if last_check else ''
    new = [report for report in reports if report > newest]
    changed = [report for report, versions in reports.items() if report <= newest and
               {f['accessionNumber'] for f in versions if f['filingDate'] >= since} - _stored_filings(cik, report)]
    if changed:
        reports |= list_13f_reports(cik, since=min(changed))  # with the versions that were filed long ago
    return [report for report in sorted(new + changed) if store_report(cik, report, reports[report], map_new_cusips)]


def fetch_all_past_allocations(cik):
    '''Download the complete filing history of a fund, skipping reports that are already stored.'''
    reports = list_13f_reports(cik)
    if not reports:
        print(f'No 13F filings found for CIK {cik}')
        return
    update_fund_data(cik, {'earliest_filing_date': min(reports)})
    for report in sorted(set(reports) - set(stored_reports(cik))):
        try:
            store_report(cik, report, reports[report])
        except requests.exceptions.RequestException as e:
            print(f'Skipping {report}: {e}')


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


def generate_investment_allocations(cik, last_check=''):
    '''Fetch whatever a fund has filed since the last check. Returns the dates of its newest report and of the ones
    that changed.'''
    cik = cik.zfill(10)
    changed = fetch_new_filings(cik, last_check)
    return publish_latest_allocations(cik), changed


if __name__ == '__main__':
    print(generate_investment_allocations('0001067983'))  # Berkshire Hathaway

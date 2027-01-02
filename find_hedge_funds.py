'''
Adds hedge funds that are missing in top_funds.json. Runs monthly on GitHub (.github/workflows/find_funds.yml).

About 9,000 managers file 13F reports, and most of them are banks, pension funds and wealth managers. Who runs
hedge funds is on Form ADV: there, every investment adviser in the US says how many hedge funds and other private
funds it has, and what they are worth. The SEC publishes these answers every month.

This only adds the names. The daily job then loads all reports of the new funds, and the weekly job backtests them.
'''
import csv
import io
import re
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from statistics import median

import pandas as pd
from requests.exceptions import HTTPError

from fetch_hedge_fund_allocations import combine_versions, list_13f_reports, load_top_funds, save_top_funds, sec_get

ADVISERS_URL = ('https://www.sec.gov/data-research/sec-markets-data/'
                'information-about-registered-investment-advisers-exempt-reporting-advisers')
INDEX_URL = 'https://www.sec.gov/Archives/edgar/full-index/{}/QTR{}/form.idx'
# Hedge funds have to be this share of the money that the adviser manages. Less is enough if it is a lot of money.
MIN_SHARE, MIN_SHARE_IF_LARGE, LARGE = 0.25, 0.1, 500e6
# A year of reports with about this many holdings. Holding companies report the same one or two stakes forever.
MIN_REPORTS, MIN_POSITIONS = 4, 5
NOT_HEDGE_FUNDS = {
    '0000883803', '0001844880',  # have the name of one by chance: Griffin Asset Management, Insight Advisors
    '0001519611', '0001616628',  # consultants who run funds of hedge funds for others: Cerity Partners OCIO, Wilshire
    '0001596800',  # an asset manager with some large hedge funds: Connor, Clark & Lunn
}
LEGAL_FORMS = {'LLC', 'LP', 'LLP', 'INC', 'LTD', 'CO', 'CORP', 'CORPORATION', 'COMPANY', 'LIMITED', 'PLC', 'ADV'}


def name_key(name):
    '''The same for D. E. Shaw & Co., L.P. on one form and D E SHAW & CO, INC. /NY/ on another.'''
    name = re.sub(r'\s*(/[A-Z ]+/?|\(FORMERLY .*\))$', '', name.upper())  # the state
    name = re.sub(r"(?<=\b[A-Z])[. ]+(?=[A-Z]\b)|[.']", '', name)  # L. P. is LP
    words = [word for word in re.findall(r'[A-Z0-9]+', name) if word not in ('AND', 'THE')]
    while len(words) > 1 and words[-1] in LEGAL_FORMS:
        words.pop()
    return ' '.join(words)


def runs_hedge_funds(adviser):
    '''Judges one row of the list. It has the number of hedge funds, but only the worth of all private funds.'''
    def number(column):
        return float(adviser.get(column, '').replace(',', '') or 0)
    private_funds = number('Count of Private Funds - 7B(1)')
    if not private_funds:
        return False
    worth = number('Total Gross Assets of Private Funds')
    hedge_funds = worth * number('Total number of Hedge funds') / private_funds
    share = hedge_funds / (number('5F(2)(c)') or worth or 1)  # advisers of private funds only do not give a total
    return share >= MIN_SHARE or share >= MIN_SHARE_IF_LARGE and hedge_funds >= LARGE


def hedge_fund_advisers():
    '''The rows of everybody who runs hedge funds in the newest lists: registered advisers and exempt ones.'''
    links = re.findall(r'href="([^"]+/(ia\d+[^"/]*\.zip))"', sec_get(ADVISERS_URL).text)  # newest first
    for exempt in (False, True):
        link = next(link for link, file in links if ('exempt' in file) == exempt)
        archive = zipfile.ZipFile(io.BytesIO(sec_get('https://www.sec.gov' + link).content))
        with archive.open(archive.namelist()[0]) as file:
            yield from filter(runs_hedge_funds, csv.DictReader(io.TextIOWrapper(file, encoding='latin-1')))


def recent_filers(today):
    '''{CIK: name} of everybody who filed a 13F report in this quarter or the one before.'''
    found, quarter = {}, pd.Period(today, 'Q')
    for period in (quarter - 1, quarter):
        try:
            index = sec_get(INDEX_URL.format(period.year, period.quarter)).content.decode('latin-1')
        except HTTPError:
            if period < quarter:
                raise
            continue  # the index of a new quarter starts on its first working day
        rows = re.findall(r'^13F-HR(?:/A)? +(.+?) {2,}(\d+) +\d{4}-\d\d-\d\d', index, re.MULTILINE)
        found |= {cik.zfill(10): name for name, cik in rows}
    return found


def hedge_funds_among(filers):
    '''The CIKs of the filers that run hedge funds. Many advisers give theirs on Form ADV, and the others have the
    same name there.'''
    by_name = defaultdict(set)
    for cik, name in filers.items():
        by_name[name_key(name)].add(cik)
    found = set()
    for adviser in hedge_fund_advisers():
        found.add(adviser['CIK#'].strip().zfill(10))
        for key in {name_key(adviser['Primary Business Name']), name_key(adviser['Legal Name'])}:
            if len(key) > 3 and len(by_name[key]) == 1:
                found |= by_name[key]
    return sorted(found & filers.keys() - NOT_HEDGE_FUNDS)


def is_worth_copying(reports):
    '''Whether the last year of reports has enough holdings.'''
    last = [combine_versions(reports[report]) for report in sorted(reports)[-MIN_REPORTS:]]
    return len(last) == MIN_REPORTS and median(0 if rows is None else len(rows) for rows in last) >= MIN_POSITIONS


def find_hedge_funds(today=None):
    '''Returns the names of the new ones.'''
    today = today or date.today()
    funds, filers, new = load_top_funds(), recent_filers(today), []
    numbers = {cik: [cik, *fund.get('other_ciks', [])] for cik, fund in funds.items()}
    known = {number for all_of_them in numbers.values() for number in all_of_them}
    stopped = {name_key(funds[cik]['name']): cik for cik, all_of_them in numbers.items()
               if not filers.keys() & all_of_them}
    for cik in hedge_funds_among(filers):
        if cik in known:
            continue
        try:
            reports = list_13f_reports(cik, since=(today - timedelta(days=500)).isoformat())
            if not is_worth_copying(reports):
                continue
        except Exception as e:  # the others matter more, and next month this one is tried again
            print(f'{filers[cik]} ({cik}) failed: {type(e).__name__}: {e}')
            continue
        earlier = stopped.get(name_key(filers[cik]))
        if earlier:  # a fund that goes on under a new number
            funds[earlier].setdefault('other_ciks', []).append(cik)
        else:
            funds[cik] = {'name': filers[cik]}
        new.append(filers[cik])
        print(f'{filers[cik]} ({cik})' + (f' continues {earlier}' if earlier else ''))
    save_top_funds(funds)
    return new


if __name__ == '__main__':
    print(f'{len(find_hedge_funds())} new funds')

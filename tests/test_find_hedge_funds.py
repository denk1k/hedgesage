'''Offline tests on made-up data. Run all with: python -m unittest discover tests'''
import contextlib
import csv
import io
import os
import sys
import tempfile
import unittest
import zipfile
from datetime import date
from unittest.mock import MagicMock, patch

from requests.exceptions import HTTPError

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import find_hedge_funds as finder
from fetch_hedge_fund_allocations import load_top_funds, save_top_funds


def adviser(name='X', hedge_funds=1, private_funds=1, worth=100e6, manages=100e6, cik=''):
    '''One row of the SEC's list, with its spaces. Advisers of private funds only do not say what they manage.'''
    row = {'CIK#': cik, 'Primary Business Name': name, 'Legal Name': name + ', L.P.',
           'Count of Private Funds - 7B(1)': f'      {private_funds}',
           'Total number of Hedge funds': f'{hedge_funds or ""}',
           'Total Gross Assets of Private Funds': f'      {worth:,.2f}'}
    return row if manages is None else row | {'5F(2)(c)': f'      {manages:,.2f}'}


class FinderTests(unittest.TestCase):
    def test_who_runs_hedge_funds(self):
        for known, expected in (
                ({}, True), ({'hedge_funds': 0}, False), ({'private_funds': 0, 'hedge_funds': 0}, False),
                ({'worth': 20e6}, False),                     # a fifth of a small adviser
                ({'worth': 2e9, 'manages': 15e9}, True),      # less, but a lot of money
                ({'worth': 2e9, 'manages': 90e9}, False),     # a bank with a few hedge funds
                ({'private_funds': 9, 'worth': 9e8, 'manages': 9e8}, False),  # mostly private equity
                ({'manages': None}, True), ({'manages': None, 'private_funds': 9}, False)):
            with self.subTest(known=known):
                self.assertEqual(finder.runs_hedge_funds(adviser(**known)), expected)

    def test_names_are_the_same_in_every_spelling(self):
        for a, b in (('D. E. Shaw & Co., L.P.', 'D E SHAW & CO, INC. /NY/'),
                     ('The Baupost Group, L.L.C.', 'BAUPOST GROUP LLC/MA'),
                     ("O'CONNOR, A DISTINCT BUSINESS UNIT", 'OConnor, a Distinct Business Unit Ltd'),
                     ('SCULPTOR CAPITAL LP', 'Sculptor Capital LP (formerly Och-Ziff Capital Management)')):
            with self.subTest(a=a):
                self.assertEqual(finder.name_key(a), finder.name_key(b))
        self.assertNotEqual(finder.name_key('Tiger Global Management LLC'), finder.name_key('Tiger Management LLC'))

    def find(self, advisers, filers, positions, new_index=b''):
        '''positions: {CIK: number of holdings in each of its reports}'''
        def archive(rows):
            text, file = io.StringIO(), io.BytesIO()
            table = csv.DictWriter(text, rows[0])
            table.writeheader()
            table.writerows(rows)
            with zipfile.ZipFile(file, 'w') as packed:
                packed.writestr('LIST.CSV', text.getvalue().encode('latin-1'))
            return file.getvalue()
        folder, index = '/files/advisers-exempt-reporting-advisers', ''.join(
            f'{form:<17}{name:<62}{int(cik):<12}2026-11-16  edgar/data/x.txt\n'
            for cik, name in filers.items() for form in ('13F-HR', '4'))
        pages = {
            finder.ADVISERS_URL: ''.join(f'<a href="{folder}/{file}.zip">' for file in (
                'ia120126-exempt', 'ia120126', 'ia110226-exempt', 'ia110226-registered')),
            f'https://www.sec.gov{folder}/ia120126.zip': archive(advisers),
            f'https://www.sec.gov{folder}/ia120126-exempt.zip': archive([adviser('NOBODY', manages=None)]),
            finder.INDEX_URL.format(2026, 4): index.encode(), finder.INDEX_URL.format(2027, 1): new_index}

        def sec_get(url):
            if pages[url] is None:
                raise HTTPError('403 Client Error: Forbidden for url: ' + url)
            return MagicMock(text=pages[url], content=pages[url])
        answers = {'sec_get': sec_get,
                   'list_13f_reports': lambda cik, since: dict(enumerate(positions[cik])),
                   'combine_versions': lambda number: range(number) if number else None}
        with patch.multiple(finder, **answers), contextlib.redirect_stdout(io.StringIO()):
            return finder.find_hedge_funds(date(2027, 1, 20))

    def test_hedge_funds_are_added_and_holding_companies_are_not(self):
        names = ['KNOWN CAPITAL', 'BY NUMBER', 'OTHER NAME', 'FEW STAKES', 'JUST STARTED', 'BROKEN FILING', 'BANK',
                 'TWO FIRMS']
        number = {name: f'{n:010}' for n, name in enumerate(names, 1)}
        filers = {cik: f'{name} LLC' for name, cik in number.items()} | {'0000000099': 'Two Firms Inc.'}
        filers[number['BY NUMBER']] = 'FORMERLY CALLED SOMETHING ELSE'
        advisers = [adviser(name, 0 if name == 'BANK' else 1, cik='2' if name == 'BY NUMBER' else '') for name in names]
        positions = {number[name]: [30] * 4 for name in ('KNOWN CAPITAL', 'BY NUMBER', 'OTHER NAME', 'TWO FIRMS')}
        positions |= {number['FEW STAKES']: [40, 2, 2, 2, 0], number['JUST STARTED']: [30] * 3}
        with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):
            save_top_funds({number['KNOWN CAPITAL']: {'name': 'KNOWN CAPITAL LLC'}})
            self.assertEqual(self.find(advisers, filers, positions),
                             ['FORMERLY CALLED SOMETHING ELSE', 'OTHER NAME LLC'])
            self.assertEqual(list(load_top_funds()), ['0000000001', '0000000002', '0000000003'])
            self.assertEqual(self.find(advisers, filers, positions, new_index=None), [])  # nobody new any more

    def test_a_fund_that_goes_on_under_a_new_number_is_not_a_new_one(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):
            save_top_funds({'0000000001': {'name': 'ACME CAPITAL LLC'}, '0000000002': {'name': 'OTHER LLC'}})
            filers = {'0000000002': 'OTHER LLC', '0000000003': 'Acme Capital, L.P.'}
            advisers, positions = [adviser('ACME CAPITAL'), adviser('OTHER')], {'0000000003': [9] * 4}
            for new in (['Acme Capital, L.P.'], []):
                self.assertEqual(self.find(advisers, filers, positions), new)
            self.assertEqual(load_top_funds(), {
                '0000000001': {'name': 'ACME CAPITAL LLC', 'other_ciks': ['0000000003']},
                '0000000002': {'name': 'OTHER LLC'}})


if __name__ == '__main__':
    unittest.main()

'''Offline tests on made-up data. Run all with: python -m unittest discover tests'''
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import backtester
import data_downloader
import fetch_hedge_fund_allocations as filings
import filing_prices
import runner_do_point_in_time_backtests as walk_forward
import runner_incremental_backtests as incremental
import runner_update_allocations as daily


def info_table(*rows):
    '''13F information table. Row: (cusip, value, shares) or (cusip, value, shares, 'Put'/'Call').'''
    body = ''.join(
        f'<infoTable><nameOfIssuer>X</nameOfIssuer><cusip>{r[0]}</cusip><value>{r[1]}</value>'
        f'<shrsOrPrnAmt><sshPrnamt>{r[2]}</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>'
        + (f'<putCall>{r[3]}</putCall>' if len(r) > 3 else '') + '</infoTable>' for r in rows)
    return f'<informationTable xmlns="http://www.sec.gov/x">{body}</informationTable>'.encode()


class QuietTest(unittest.TestCase):
    '''Runs in an empty folder, because all project paths are relative, and hides progress output.'''

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        silence = contextlib.redirect_stdout(io.StringIO())
        silence.__enter__()
        self.addCleanup(silence.__exit__, None, None, None)


class FilingTests(QuietTest):
    def test_split_positions_add_up_and_options_are_left_out(self):
        xml = info_table(('037833100', 3000, 10), ('037833100', 1000, 5), ('594918104', 4000, 10),
                         ('78462F103', 9000, 20, 'Put'))
        rows = filings.build_allocations(filings.parse_13f_holdings(xml, '2025-02-14'),
                                         {'037833100': 'AAPL', '594918104': 'MSFT'})
        self.assertEqual(dict(zip(rows['ticker'], rows['allocation_percent'])), {'AAPL': 50, 'MSFT': 50})
        self.assertEqual(rows['shares'].tolist(), [15, 10])

    def test_options_that_are_not_marked_are_left_out_too(self):
        os.makedirs('sec')
        filings.save_cusip_ct({'78462F103': 'SPY', '594918104': 'MSFT', '037833100': 'AAPL', '22160K105': 'COST',
                               '05534B760': 'BCE', '002121101': 'ATEN'})
        # Orsted and BP with codes that somebody made up, BCE as it is listed in Toronto, and the code of the Brazil
        # Fund in London.
        stocks = ['BYT16L900', '079805909', '05534B950', '002121954']
        options = ['78462F953', '594918904', '037833950', '22160K905']
        for codes, shares, left in ((options + stocks, 100, stocks),
                                    # Somebody who held the stock took the wrong line from the list of the SEC.
                                    (options, 1234, options), (options[:1], 2000, options[:1])):
            xml = info_table(*((code, 15000, shares) for code in codes))
            text = ''.join(f'COMPANY  COM  {code}  15  {shares:,} SH  SOLE  {shares:,}\n' for code in codes)
            for content, filed in ((xml, '2025-02-14'), (text.encode(), '2009-02-14')):
                with self.subTest(codes=codes, shares=shares, filed=filed):
                    found = filings.parse_13f_holdings(content, filed)
                    self.assertEqual(found['cusip'].tolist() if len(found) else [], left)
        marked = info_table(('78462F103', 15000, 100, 'Put'), ('594918904', 15000, 100))
        self.assertEqual(filings.parse_13f_holdings(marked, '2025-02-14')['cusip'].tolist(), ['594918904'])
        xml = info_table(*((code, 15000, 100) for code in options))
        self.assertEqual(filings.parse_13f_holdings(xml, '2025-02-14', corrected=options)['cusip'].tolist(), options)
        common = xml.replace(b'<cusip>', b'<titleOfClass>COM</titleOfClass><cusip>')
        self.assertEqual(filings.parse_13f_holdings(common, '2025-02-14')['cusip'].tolist(), options)
        # A report without any check digits: BCE in Toronto is not the only one that gets a right one then.
        for codes, left in ((options, []), (options[:3], options[:3])):
            text = ''.join(f'COMPANY  COM  {code[:8]}  15  100 SH  SOLE  100\n' for code in codes)
            with self.subTest(codes=codes, width=8):
                found = filings.parse_13f_holdings(text.encode(), '2009-02-14')
                self.assertEqual([code[:8] for code in found['cusip']] if len(found) else [], [c[:8] for c in left])

    def test_short_positions_are_left_out(self):
        text = '''
FREMONT GENERAL CORP      COMMON   357288109   $    368,927.00    16,900  SH  SOLE    16,900
FRONTIER AIRLS INC NEW    COMMON   359065109   $   (273,243.42)  (27,939) SH  SOLE   (27,939)
IMC GLOBAL INC            COMMON   449669100   $   (273,243.42)   27,939  SH  SOLE    27,939
FRONTIER OIL CORP         COMMON   35914P105   $  3,206,505.00    72,300  SH  SOLE    72,300
'''
        self.assertEqual(filings.parse_13f_holdings(text.encode(), '2009-02-14')['cusip'].tolist(),
                         ['357288109', '35914P105'])

    def test_options_that_say_so_in_their_name(self):
        for name, left in (('PUT - SPY 100 @ 505 EXP 04/19/2024', 0), ('PUT SPY 07/19/19 295 S&P DEPOSITORY', 0),
                           ('ASML Holdings N.V. Jan 340 Put', 0), ('CATERPILLAR INC DEL CALL', 0),
                           ('ISHARES TR INDEX RUSSELL 2000PUT', 0), ('TLT 10/15/2021 PUT 145', 0),
                           ('SPY 10/19/13 P160', 0), ('CALL 100 INTEL CORP', 0), ("D CALL- QAV 100 @ 27 OCT 27'S", 0),
                           ('PUT/SPY(SFBQC)', 0), ('CALL MO JAN 40', 0), ('DELL INC -- CALL OPTION', 0),
                           ('OPTION CARE HEALTH INC', 1), ('GLOBAL X NASD 100 COV CALL', 1), ('CALL-NET INC', 1),
                           ('Allstate Corp Pfd 6.625 Call', 1), ('BEO ENHANCED S&P COVERED CALL', 1)):
            xml = info_table(('99D7B7HG3', 15000, 100)).replace(b'>X<', f'>{name.replace("&", "&amp;")}<'.encode())
            with self.subTest(name=name):
                self.assertEqual(len(filings.parse_13f_holdings(xml, '2025-02-14')), left)

    def test_options_that_are_only_marked_in_the_title_of_the_class(self):
        for title, shares, left in (('PUT', 200, 0), ('CALL', 100, 0), ('OPT', 100, 0), ('EQUITY CALL OPTION', 1234, 0),
                                    ('CALL LKD 41', 200, 1), ('OPT YLD DIV', 200, 1), ('CALL ADDED', 200, 1),
                                    # The title of the wrong line in the list of the SEC.
                                    ('PUT', 1234, 1)):
            xml = info_table(('58933Y105', 15000, shares)).replace(
                b'<cusip>', f'<titleOfClass>{title}</titleOfClass><cusip>'.encode())
            with self.subTest(title=title, shares=shares):
                self.assertEqual(len(filings.parse_13f_holdings(xml, '2025-02-14')), left)
        for code, left in (('05534B950', 1), ('78462F953', 0)):  # BCE in Toronto, and the puts on the S&P 500
            xml = info_table((code, 15000, 100)).replace(b'<cusip>', b'<titleOfClass>PUT</titleOfClass><cusip>')
            with self.subTest(code=code):
                self.assertEqual(len(filings.parse_13f_holdings(xml, '2025-02-14')), left)

    def test_options_with_the_number_of_the_contracts(self):
        rows = [('COM', '037833100', 20_000_000, 100_000), ('COM', '594918104', 40_000_000, 100_000),
                ('CALL', '037833900', 1_000_000, 50), ('PUT', '22160K955', 900_000, 1234),
                ('COM', '78462F953', 60_000_000, 1000)]  # no title, so nobody knows what this is
        xml = info_table(*(row[1:] for row in rows)).decode()
        for title, *_ in rows:
            xml = xml.replace('</nameOfIssuer><cusip>', f'</nameOfIssuer><titleOfClass>{title}</titleOfClass><cusip>', 1)
        self.assertEqual(filings.parse_13f_holdings(xml.encode(), '2025-02-14')['cusip'].tolist(),
                         ['037833100', '594918104', '78462F953'])
        # Without the contracts, the other one can be a stock in the wrong line.
        xml = xml.replace('<value>1000000<', '<value>10000<').replace('037833900', '037833202')
        self.assertIn('22160K955', filings.parse_13f_holdings(xml.encode(), '2025-02-14')['cusip'].tolist())

    def test_a_fund_that_marks_all_its_holdings_as_options_made_a_mistake(self):
        for form, positions, calls, left in (('13F-HR', 12, 0, 12), ('13F-HR', 2, 0, 0), ('13F-HR/A', 12, 0, 0),
                                             ('13F-HR', 60, 1, 60), ('13F-HR', 12, 1, 0)):
            xml = info_table(*(('037833100', 15000, 100, 'Call' if i < calls else 'Put') for i in range(positions)))
            filing = {'cik': '1', 'form': form, 'filingDate': '2026-05-08', 'accessionNumber': '1', 'amendment': None,
                      'rows': {}}
            with (self.subTest(form=form, positions=positions, calls=calls),
                  patch.object(filings, 'sec_get') as sec_get):
                sec_get.return_value.content = xml
                found = filings.download_holdings(filing)[0]
                self.assertEqual(len(found[found['value'] > 0]) if len(found) else 0, left)

    def test_a_fund_with_nothing_but_options_has_sold_its_stocks(self):
        xml = info_table(('78462F103', 9000, 20, 'Put'), ('037833100', 3000, 10, 'Call'))
        text = '''FORM 13F INFORMATION TABLE VALUE TOTAL: ${total} (THOUSANDS)
SPDR TR      UNIT SER 1  78462F103    90,000  2,000,000 SH  PUT   SOLE   2,000,000
APPLE INC    COM         037833100    30,000  1,000,000 SH  CALL  SOLE   1,000,000
'''.format
        for content, whole_report, codes in ((xml, True, [filings.NO_CUSIP]), (xml, False, []), (info_table(), True, []),
                                             (text(total='120,000').encode(), True, [filings.NO_CUSIP]),
                                             (text(total='120,000').encode(), False, []),
                                             # There are more positions, but they could not be read.
                                             (text(total='250,000').encode(), True, [])):
            with self.subTest(content=content[:60], whole_report=whole_report):
                found = filings.parse_13f_holdings(content, '2007-02-14', whole_report)
                self.assertEqual(found['cusip'].tolist() if len(found) else [], codes)
                self.assertEqual(found['value'].sum() if len(found) else 0, 0)

    def test_a_position_listed_under_two_kinds_of_discretion(self):
        def rows(*discretion, total=''):
            tables = [info_table(('918204108', 5811129, 66863751)).decode().replace(
                '</infoTable>', f'<investmentDiscretion>{d}</investmentDiscretion></infoTable>') for d in discretion]
            body = ''.join(table.split('>', 1)[1].rsplit('<', 1)[0] for table in tables)
            report = f'{total}<informationTable>{body}</informationTable>'.encode()
            return len(filings.parse_13f_holdings(report, '2022-11-14'))
        self.assertEqual(rows('DFND', 'OTR'), 1)
        self.assertEqual(rows('DFND', 'DFND', 'OTR', 'OTR'), 2)  # two managers with the same number of shares
        cover = '<tableValueTotal>{}</tableValueTotal>'.format
        self.assertEqual(rows('DFND', 'OTR', total=cover(5811129)), 1)
        self.assertEqual(rows('SOLE', 'DFND', total=cover(2 * 5811129)), 2)  # the total counts both

    def test_values_are_in_dollars_whatever_unit_was_filed(self):
        for filed, value in (('2022-11-14', 15), ('2025-02-14', 15000), ('2023-02-14', 15), ('2022-11-14', 15000),
                             ('1999-08-19', 0.015)):  # in millions
            with self.subTest(filed=filed, value=value):
                holdings = filings.parse_13f_holdings(info_table(('037833100', value, 100)), filed)
                self.assertEqual(holdings['value'].tolist(), [15000])
        # A report with nothing but bonds: 400 or 4,000 dollars for a face value of 1,000.
        for filed, value, dollars in (('2022-11-14', 400, 400), ('2025-02-14', 400, 400), ('2012-11-14', 4, 4000)):
            with self.subTest(filed=filed, value=value):
                holdings = filings.parse_13f_holdings(info_table(('037833AK6', value, 1000)), filed)
                self.assertEqual(holdings['value'].tolist(), [dollars])

    def test_a_value_that_was_too_large_for_the_program_of_the_fund(self):
        rows = filings.parse_13f_holdings(b'''
GENERAL ELEC CO                COMMON STOCK     369604103  1412663 26654020 SH       DEFINED             5619794  9921523 11112703
GENERAL ELEC CO                COMMON STOCK     369604103 -2147483 56912681 SH       OTHER              15169420 33821344  7921917
GENERAL GROWTH PPTYS INC COM   COMMON STOCK     370021107      899    28325 SH       DEFINED                 400        0    27925
GENERAL MLS INC 1 COM & 1      COMMON STOCK     370334104    11475   299996 SH       DEFINED              103336    88282   108378
''', '2000-08-14')
        self.assertEqual(rows['shares'].tolist(), [26_654_020, 56_912_681, 28_325, 299_996])
        self.assertEqual((rows['value'] / rows['shares']).round().tolist(), [53, 53, 32, 38])

    def test_cusips_and_tickers_are_normalized(self):
        self.assertEqual(filings.normalize_cusip(' 37833100 '), '037833100')
        self.assertEqual(filings.normalize_cusip('g0176j109'), 'G0176J109')
        self.assertEqual(filings.normalize_cusip('37O4421O5'), '370442105')
        self.assertEqual(filings.normalize_cusip('M619IJ100'), 'M6191J100')
        self.assertEqual(filings.normalize_cusip('9EQ0HMNO0'), '9EQ0HMNO0')  # made up, no matter how it is read
        known = {'037833100': 'AAPL', '92857W209': 'N/A', '003783310': 'N/A', '758111090': 'N/A'}
        self.assertEqual(filings.complete_cusip('003783310', known), '037833100')
        self.assertEqual(filings.complete_cusip('092857W20', known), '92857W209')
        # Here the check digit fits with the zero as well, but the ticker shows which one is meant.
        self.assertEqual(filings.complete_cusip('058933110', {'589331107': 'MRK'}), '589331107')
        self.assertEqual(filings.complete_cusip('058933110', {'589331107': 'N/A'}), '058933110')
        for right in ('037833950', '075811109', '037833100'):  # a put on Apple, Beckman Coulter, Apple
            self.assertEqual(filings.complete_cusip(right, known), right)
        self.assertEqual(filings.clean_ticker('XLNXEUR'), 'XLNX')
        self.assertEqual(filings.clean_ticker(None), 'N/A')

    def test_codes_that_a_spreadsheet_took_for_numbers(self):
        os.makedirs('sec')
        filings.save_cusip_ct({'87612E106': 'TGT', '87641E106': 'N/A', '26483E100': 'N/A', '26484E100': 'N/A'})
        lines = ''.join(f'COMPANY  COM  {code}  {1000 + i}  1,000  X  123  1,000\n'
                        for i, code in enumerate(('8.7612E+110', '8.76E+110', '2.65E+104', '2.6483E+104', '9.99E+104')))
        # Two known codes look like 8.76E+110, but one of them has a ticker. None looks like 9.99E+104.
        self.assertEqual(filings.parse_13f_holdings(lines.encode(), '2005-08-14')['cusip'].tolist(),
                         ['87612E106', '87612E106', '', '26483E100', ''])

    def test_every_missing_quarter_is_fetched_and_every_one_that_changed(self):
        os.makedirs('sec/past_allocations/0000000001')
        with open('sec/past_allocations/0000000001/2025-12-31.csv', 'w') as f:
            f.write('cusip,accessionNumber\n037833100,A\n')
        new = ['2026-03-31', '2026-06-30', '2026-09-30']
        for later, last_check, expected in (
                ([], '2026-11-20', new), (['2026-11-18'], '2026-11-20', ['2025-12-31', *new]),  # years later, too
                (['2026-10-30'], '2026-11-20', new), (['2026-10-30'], '', ['2025-12-31', *new])):
            listed = {r: [{'filingDate': '2026-11-16', 'accessionNumber': r}] for r in reversed(new)}
            listed['2025-12-31'] = [{'filingDate': '2026-02-14', 'accessionNumber': 'A'},
                                    *({'filingDate': filed, 'accessionNumber': 'B'} for filed in later)]
            with self.subTest(later=later, last_check=last_check), \
                    patch.object(filings, 'list_13f_reports', return_value=listed), \
                    patch.object(filings, 'store_report', return_value=True):
                self.assertEqual(filings.fetch_new_filings('1', last_check), expected)

    def combine(self, *versions, cik='1'):
        '''[(code, number of shares, accession number)] from versions of one report. Version: (form, filing date, size,
        what it does to the one before, {code: number of shares}). The accession numbers are a, b, c...'''
        listed = [{'cik': cik, 'form': form, 'filingDate': filed, 'size': size, 'accessionNumber': name}
                  for name, (form, filed, size, _, _) in zip('abcd', versions)]
        contents = {name: (pd.DataFrame([{'nameOfIssuer': c, 'cusip': c, 'value': n, 'shares': n}
                                         for c, n in rows.items()]), amendment)
                    for name, (_, _, _, amendment, rows) in zip('abcd', versions)}
        with patch.object(filings, 'download_holdings', side_effect=lambda f: contents[f['accessionNumber']]):
            found = filings.combine_versions(listed)
        return sorted(zip(found['cusip'].str.lstrip('0'), found['shares'], found['accessionNumber']))

    def test_a_correction_replaces_the_report_if_it_is_complete_and_came_soon(self):
        before, after = {'A': 1, 'B': 2, 'C': 3}, {'A': 1, 'B': 2, 'C': 4}
        original = ('13F-HR', '2026-08-10', 1000, 'all', before)
        for later, used in ((('13F-HR/A', '2026-08-10', 990, 'all', after), 'b'),
                            (('13F-HR/A', '2026-09-20', 1100, 'all', after), 'b'),
                            (('13F-HR/A', '2026-09-20', 1100, 'adds', after), 'b'),  # but it repeats everything
                            (('13F-HR/A', '2026-09-20', 300, 'all', {'C': 4}), 'a'),
                            (('13F-HR/A', '2027-02-20', 1000, 'all', after), 'a'),
                            (('13F-HR', '2027-05-14', 1100, 'all', after), 'a')):  # a later report with the wrong date
            with self.subTest(later=later):
                shares = after if used == 'b' else before
                self.assertEqual(self.combine(original, later), [(c, n, used) for c, n in shares.items()])
        self.assertEqual(self.combine(later), [(c, n, 'a') for c, n in after.items()])
        # Renaissance once restated only the rows that had changed.
        self.assertEqual(self.combine(original, ('13F-HR/A', '2026-09-20', 300, 'rows', {'C': 4, 'D': 5})),
                         [('A', 1, 'a'), ('B', 2, 'a'), ('C', 4, 'b'), ('D', 5, 'b')])

    def test_holdings_that_were_secret_at_first_are_added(self):
        before = {'A': 10, 'B': 20, 'C': 30, 'D': 40}
        original, rows = ('13F-HR', '2026-08-10', 1000, 'all', before), [(c, n, 'a') for c, n in before.items()]
        added = ('13F-HR/A', '2027-11-20', 900, 'adds', {'D': 90, 'E': 50})
        twice = ('13F-HR/A', '2027-11-21', 900, 'adds', added[4])
        self.assertEqual(self.combine(original, added, twice), [*rows, ('D', 90, 'b'), ('E', 50, 'b')])
        self.assertEqual(self.combine(original, added, twice, cik=filings.GIVES_NEW_NUMBERS),
                         [*rows, ('D', 50, 'b'), ('E', 50, 'b')])
        # These say that they add holdings, but are new versions of everything, and they come too late.
        for again in ({'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}, {'A': 11, 'B': 21, 'X': 5}):
            with self.subTest(again=again):
                self.assertEqual(self.combine(original, ('13F-HR/A', '2027-02-20', 1000, 'adds', again)), rows)

    def test_a_report_without_holdings_is_replaced_when_they_are_published(self):
        empty = ('13F-HR', '2026-08-10', 4000, 'all', {})
        complete, corrected = (('13F-HR/A', f'2027-08-{day}', 900_000, 'all', {'A': day}) for day in (10, 20))
        for later, used in (([complete], ('A', 10, 'b')), ([complete, corrected], ('A', 20, 'c')),
                            ([('13F-HR/A', '2026-08-11', 4100, 'all', {}), complete], ('A', 10, 'c'))):
            with self.subTest(later=later):
                self.assertEqual(self.combine(empty, *later), [used])

    def test_a_fund_that_keeps_all_its_holdings_secret(self):
        cover = '<isConfidentialOmitted>{}</isConfidentialOmitted>'.format
        nothing = info_table((filings.NO_CUSIP, 0, 0))
        filing = {'cik': '1', 'form': '13F-HR', 'filingDate': '2026-05-11', 'size': 4000, 'accessionNumber': 'a',
                  'amendment': None, 'rows': {}}
        later = {**filing, 'form': '13F-HR/A', 'filingDate': '2027-05-11', 'accessionNumber': 'b', 'amendment': 'adds'}
        pages = {'a': cover('true').encode() + nothing, 'b': info_table(('037833100', 15000, 100))}
        with patch.object(filings, 'sec_get', side_effect=lambda url: MagicMock(content=pages[url[-5]])):
            self.assertIsNone(filings.combine_versions([filing]))
            self.assertEqual(filings.combine_versions([filing, later])['accessionNumber'].tolist(), ['b'])
            pages['a'] = cover('false').encode() + nothing
            self.assertEqual(filings.combine_versions([filing])['cusip'].tolist(), [filings.NO_CUSIP])
            # A small part of the portfolio is secret, and a correction without any holdings changes nothing.
            pages['a'] = cover('true').encode() + pages['b']
            self.assertEqual(filings.combine_versions([filing])['cusip'].tolist(), ['037833100'])
            pages['b'] = cover('true').encode() + nothing
            soon = {**later, 'filingDate': '2026-05-12', 'amendment': 'all'}
            self.assertEqual(filings.combine_versions([filing, soon])['accessionNumber'].tolist(), ['a'])

    def test_amendments_say_what_they_do(self):
        filing = {'cik': '1', 'form': '13F-HR/A', 'filingDate': '2011-08-10', 'accessionNumber': 'x',
                  'amendment': None, 'rows': {}}
        text = """Check here if Amendment [X]; Amendment Number: 1 This Amendment (Check only one box): [{}] is a
restatement.\n  [{}] adds new holdings entries.
APPLE INC   COM   037833100   3,400   10,000 SH   SOLE   10,000"""
        table = info_table(('037833100', 3400, 10000)).decode()
        cases = [(text.format(' ', 'X'), 'adds'), (text.format('X', ' '), 'all'), (text.format('X', 'X'), 'all'),
                 (text.format(' ', ' '), 'all'), (f'<amendmentType>NEW HOLDINGS</amendmentType>{table}', 'adds'),
                 (f'<ns1:amendmentType>RESTATEMENT</ns1:amendmentType>{table}', 'all')]
        for content, does in cases:
            with self.subTest(content=content[:160]), patch.object(filings, 'sec_get') as get:
                get.return_value.content = content.encode()
                holdings, said = filings.download_holdings(filing)
                self.assertEqual((holdings['value'].tolist(), said), ([3_400_000], does))
                for known in ('adds', 'rows', 'all'):  # from the list of corrections
                    self.assertEqual(filings.download_holdings(filing | {'amendment': known})[1], known)

    def test_a_row_with_the_code_of_another_security_is_corrected(self):
        xml = info_table(('037833100', 3400, 10000), ('594918104', 900, 30)).replace(b'>X<', b'>APPLE INC<', 1)
        filing = {'cik': '1', 'form': '13F-HR', 'filingDate': '2026-08-10', 'accessionNumber': 'x', 'amendment': None,
                  'rows': {'APPLE INC': {'cusip': '023135106', 'shares': 1000}, '594918104': {'value': 9000}}}
        with patch.object(filings, 'sec_get') as get:
            get.return_value.content = xml
            holdings = filings.download_holdings(filing)[0]
        self.assertEqual(holdings[['cusip', 'value', 'shares']].values.tolist(),
                         [['023135106', 3400, 1000], ['594918104', 9000, 30]])

    def test_a_stored_report_is_only_replaced_by_something_new(self):
        rows = pd.DataFrame({'nameOfIssuer': ['X', 'X'], 'cusip': ['037833100'] * 2, 'value': [3, 1], 'shares': [3, 1],
                             'filingDate': ['2026-08-10', '2026-11-20'], 'accessionNumber': ['a', 'b']})
        with patch.object(filings, 'get_cusip_tickers', return_value={'037833100': 'AAPL'}):
            for found, stored in ((rows[:1], True), (rows[:1], False), (None, False), (rows, True), (rows, False)):
                with patch.object(filings, 'combine_versions', return_value=found):
                    self.assertEqual(filings.store_report('1', '2026-06-30', []), stored)
        stored = pd.read_csv('sec/past_allocations/0000000001/2026-06-30.csv')
        self.assertEqual(stored[['allocation_percent', 'filingDate']].values.tolist(),
                         [[75, '2026-08-10'], [25, '2026-11-20']])
        filings.publish_latest_allocations('1')
        self.assertEqual(pd.read_csv('sec/allocations/0000000001.csv')['allocation_percent'].tolist(), [100])

    def test_dates_are_quarter_ends_and_known_mistakes_are_corrected(self):
        recent = {'form': ['13F-HR', '13F-HR', '13F-HR', '13F-NT', '13F-HR'], 'size': [1] * 5,
                  'accessionNumber': ['a', 'b', 'c', 'd', 'e'],
                  'reportDate': ['2010-08-12', '2007-09-28', '2003-03-31', '2009-12-31', '2005-03-31'],
                  'filingDate': ['2010-08-12', '2010-05-03', '2004-05-10', '2010-02-01', '2005-05-10']}
        os.makedirs('sec')
        with open('sec/filing_corrections.json', 'w') as f:
            json.dump({'c': {'reportDate': '2004-03-31'}, 'e': {'reportDate': None}}, f)
        with patch.object(filings, 'sec_get') as get:
            get.return_value.json.return_value = {'filings': {'recent': recent}}
            self.assertEqual({report: [f['accessionNumber'] for f in versions]
                              for report, versions in filings.list_13f_reports('1').items()},
                             {'2010-06-30': ['a'], '2007-09-30': ['b'], '2004-03-31': ['c']})

    def test_a_fund_that_filed_under_several_numbers(self):
        filings.save_top_funds({'0000000001': {'name': 'X LP', 'other_ciks': ['0000000002']}, '0000000003': {}})
        # With its new number, this fund filed its report of December again.
        reports = {'1': {'2026-06-30': 'a', '2026-09-30': 'b', '2025-12-31': 'e'},
                   '2': {'2025-12-31': 'c', '2026-06-30': 'd'}}
        late = {'e': '2026-05-15'}

        def answer(url):
            page = MagicMock(content=info_table(('037833100', 15000, 100)))
            listed = re.search(r'CIK0*(\d)\.json', url)
            if listed:
                rows = reports[listed[1]]
                page.json.return_value = {'filings': {'recent': {
                    'form': ['13F-HR'] * len(rows), 'size': [1] * len(rows), 'accessionNumber': list(rows.values()),
                    'reportDate': list(rows), 'filingDate': [late.get(number, day) for day, number in rows.items()]}}}
            return page
        with patch.object(filings, 'sec_get', side_effect=answer) as get:
            listed = filings.list_13f_reports('0000000001')
            self.assertEqual({report: versions[0]['accessionNumber'] for report, versions in listed.items()},
                             {'2025-12-31': 'c', '2026-06-30': 'a', '2026-09-30': 'b'})
            for report, page in (('2025-12-31', '2/c.txt'), ('2026-09-30', '1/b.txt')):
                filings.combine_versions(listed[report])
                self.assertTrue(get.call_args.args[0].endswith(f'/data/{page}'))

    def test_a_new_fund_gets_its_whole_history_and_the_date_it_starts(self):
        reports = [str(date.today() - timedelta(days=age)) for age in (90, 180)]
        listed = {r: [{'filingDate': r, 'accessionNumber': r}] for r in reports}
        with patch.object(filings, 'list_13f_reports', return_value=listed), \
                patch.object(filings, 'store_report', return_value=True):
            self.assertEqual(filings.fetch_new_filings('1'), reports[::-1])
        with open('top_funds.json') as f:
            self.assertEqual(json.load(f)['0000000001']['earliest_filing_date'], reports[-1])

    def test_old_filings_that_cannot_be_read_are_not_tried_again_every_day(self):
        with patch.object(filings, 'list_13f_reports', return_value={'2009-03-31': []}), \
                patch.object(filings, 'store_report') as store:
            self.assertEqual(filings.fetch_new_filings('1'), [])
        store.assert_not_called()
        # The last report says that nothing is held, and there is an older one that could be read.
        os.makedirs('sec/past_allocations/0000000001')
        with open('sec/past_allocations/0000000001/2012-09-30.csv', 'w') as f:
            f.write('cusip,accessionNumber\n037833100,A\n')
        listed = {'2012-12-31': [{'filingDate': '2013-01-23', 'accessionNumber': 'B'}]}
        for last_check, tried in (('2026-11-20', 0), ('2013-01-25', 1), ('', 1)):
            with self.subTest(last_check=last_check), \
                    patch.object(filings, 'list_13f_reports', return_value=listed), \
                    patch.object(filings, 'store_report', return_value=False) as store:
                self.assertEqual(filings.fetch_new_filings('1', last_check), [])
                self.assertEqual(store.call_count, tried)

    def test_one_broken_fund_does_not_stop_the_daily_job(self):
        with open('top_funds.json', 'w') as f:
            json.dump({c: {'name': c} for c in 'abc'}, f)
        daily.save_allocations_meta({'c': {'technical_update_date': '2026-10-01'}})

        def update(cik, last_check):
            self.assertEqual(last_check, '2026-10-01' if cik == 'c' else '')
            if cik == 'a':
                raise ValueError('broken filing')
            return '2026-09-30', ['2026-09-30']
        with patch.object(daily, 'generate_investment_allocations', side_effect=update), \
                patch.object(daily, 'repair_values', return_value={'b'}) as repair, \
                patch.object(daily, 'publish_latest_allocations') as publish:
            self.assertEqual(daily.update_all(), ['a'])
        self.assertEqual(sorted(daily.load_allocations_meta()), ['b', 'c'])
        # What was fetched is compared with the other funds, and a repaired portfolio is published again.
        repair.assert_called_once_with({'2026-09-30'})
        publish.assert_called_once_with('b')

    def test_the_daily_job_only_raises_the_alarm_if_a_fund_keeps_failing(self):
        with open('top_funds.json', 'w') as f:
            json.dump({str(c): {'name': c} for c in range(20)}, f)
        for days, broken, expected in ((1, '1', []), (5, '1', ['1']), (1, [str(c) for c in range(20)], 10)):
            checked = str(date.today() - timedelta(days=days))
            daily.save_allocations_meta({str(c): {'technical_update_date': checked} for c in range(20)})

            def update(cik, last_check):
                if cik in broken:
                    raise ValueError('HTTP 502')
                return None, []
            with self.subTest(days=days, broken=broken), patch.object(daily, 'repair_values', return_value=set()), \
                    patch.object(daily, 'generate_investment_allocations', side_effect=update):
                failed = daily.update_all()
                self.assertEqual(failed if isinstance(expected, list) else len(failed), expected)


class ScenarioTests(unittest.TestCase):
    days = pd.date_range('2024-01-01', periods=4, tz='UTC')

    def test_the_old_holdings_earn_the_return_of_the_day_they_are_sold(self):
        prices = pd.DataFrame({'A': [10., 20, 30, 99], 'B': [1., 1, 1, 2]}, index=self.days)
        weights = pd.DataFrame({'A': [.5, 0], 'B': [0, 1.]}, index=self.days[[0, 2]])
        values, _ = backtester.scenario(weights, prices, 100., 'x')
        # Half in cash: +50 on day 2, +50 on day 3 (10 dollars per share on 5 shares), then B doubles.
        self.assertEqual(values.tolist(), [100, 150, 200, 400])

    def test_holdings_without_a_price_stay_in_cash_or_are_spread_over_the_others(self):
        # C has no price at all, and Yahoo knows only the last price of B.
        prices = pd.DataFrame({'A': [10., 20, 20, 20], 'B': [np.nan, np.nan, np.nan, 7]}, index=self.days)
        weights = pd.DataFrame({'A': [.5], 'B': [.3], 'C': [.2]}, index=self.days[:1])
        self.assertEqual(backtester.scenario(weights, prices, 100., 'x')[0].tolist(), [100, 150, 150, 150])
        self.assertEqual(backtester.scenario(weights, prices, 100., 'x', scaled=True)[0].tolist(),
                         [100, 200, 200, 200])

    def test_statistics_are_valid_json(self):
        rising = pd.Series([1., 2, 3], index=self.days[:3])
        json.dumps(backtester.compute_stats(rising), allow_nan=False)


class FundTests(QuietTest):
    '''Two funds with made-up filings and prices, on disk the way the real ones are.'''

    calendar = pd.bdate_range('2020-01-01', '2024-06-28')
    fund, silent_fund = '0000000001', '0000000002'

    def setUp(self):
        super().setUp()
        rng = np.random.default_rng(1)
        moves = 1 + rng.normal(.0005, .02, (len(self.calendar), 6))
        self.closes = pd.DataFrame(100 * moves.cumprod(axis=0), index=self.calendar,
                                   columns=['^GSPC', 'A', 'B', 'C', 'D', 'E'])
        os.makedirs('data/historical')
        for ticker, close in self.closes.items():
            close.rename('close').to_csv(f'data/historical/{ticker}.csv', index_label='date')
        for report in pd.date_range('2020-03-31', '2024-03-31', freq='QE'):
            weights = rng.dirichlet(np.ones(5)) * 100
            self.file(self.fund, report, report + pd.Timedelta(days=44), zip('ABCDE', weights))
            if report < pd.Timestamp('2022-01-01'):
                self.file(self.silent_fund, report, report + pd.Timedelta(days=44), [('A', 100)])
        with open('top_funds.json', 'w') as f:
            json.dump({self.fund: {'name': 'Active'}, self.silent_fund: {'name': 'Silent'}}, f)

    def file(self, cik, report, filed, rows):
        os.makedirs(f'sec/past_allocations/{cik}', exist_ok=True)
        price = self.closes[:report].iloc[-1]
        pd.DataFrame([{'ticker': t, 'cusip': f'A0000000{t}', 'allocation_percent': w, 'value': w * 1e6,
                       'shares': w * 1e6 / price[t], 'filingDate': f'{filed:%Y-%m-%d}'} for t, w in rows]
                     ).to_csv(f'sec/past_allocations/{cik}/{report:%Y-%m-%d}.csv', index=False)

    def backtest(self, cik):
        return backtester.backtest_hedge_fund(cik, filing_prices.quarter_end_prices())

    def run_incremental(self):
        def fetch(tickers, start, **_):
            return self.closes.loc[start:, [t for t in tickers if t in self.closes]]
        with patch.object(incremental, 'fetch_closes', side_effect=fetch), \
                patch.object(incremental, 'download_price_history'):
            incremental.run_incremental_backtests()

    def test_updating_gives_the_same_result_as_starting_over(self):
        self.backtest(self.fund)
        truth = backtester.read_series(self.fund)
        # Cut after a quarter end but before the filing for it was published.
        truth[:'2024-04-10'].to_csv(backtester.series_path(self.fund), index_label='date')
        self.run_incremental()
        updated = backtester.read_series(self.fund)
        self.assertEqual(updated.index[-1], truth.index[-1])
        self.assertLess(float((updated / truth - 1).abs().max().max()), 1e-6)
        with open('top_funds.json') as f:
            self.assertIn('sharpe_ratio_copy', json.load(f)[self.fund]['backtest_results'])

    def test_a_late_filing_rewrites_the_original_series_only_from_its_report_date(self):
        late = 'sec/past_allocations/0000000001/2024-03-31.csv'
        os.rename(late, 'late.csv')
        self.backtest(self.fund)
        before = backtester.read_series(self.fund)
        os.rename('late.csv', late)
        self.run_incremental()
        after = backtester.read_series(self.fund)
        pd.testing.assert_frame_equal(before[:'2024-03-31'], after[:'2024-03-31'])
        self.assertFalse(np.allclose(before['PortfolioValue_fund'][-20:], after['PortfolioValue_fund'][-20:]))
        self.backtest(self.fund)
        self.assertLess(float((after / backtester.read_series(self.fund) - 1).abs().max().max()), 1e-6)

    def test_nothing_is_written_when_yahoo_has_no_prices(self):
        self.backtest(self.fund)
        backtester.read_series(self.fund)[:'2024-05-01'].to_csv(backtester.series_path(self.fund), index_label='date')
        with open(backtester.series_path(self.fund)) as f:
            before = f.read()
        self.closes = self.closes[['^GSPC', 'A']]
        with self.assertRaises(SystemExit):
            self.run_incremental()
        with open(backtester.series_path(self.fund)) as f:
            self.assertEqual(f.read(), before)

    def test_a_company_that_yahoo_forgot_gets_its_prices_from_the_filings(self):
        self.backtest(self.fund)
        truth = backtester.read_series(self.fund)['PortfolioValue_fund']
        os.remove('data/historical/B.csv')
        self.closes[['B']].iloc[-1:].rename(columns={'B': 'close'}).to_csv('data/historical/C.csv', index_label='date')
        self.backtest(self.fund)
        values = backtester.read_series(self.fund)['PortfolioValue_fund']
        # Rebalanced on the first trading day from each quarter end on, where both prices are known.
        ends = truth.index[truth.index.searchsorted(pd.date_range('2020-06-30', '2024-03-31', freq='QE', tz='UTC'))]
        self.assertLess(float((values[ends] / truth[ends] - 1).abs().max()), 0.02)
        self.assertGreater(float((values / truth - 1).abs().max()), 0.001)

    def test_a_changed_ticker_is_looked_up(self):
        self.backtest(self.fund)
        backtester.read_series(self.fund)[:'2024-05-01'].to_csv(backtester.series_path(self.fund), index_label='date')
        self.closes = self.closes.rename(columns={'B': 'NEW'})
        with patch.object(filings, '_ask_openfigi', return_value={'A0000000B': 'NEW'}) as ask:
            self.run_incremental()
        self.assertEqual(ask.call_args.args[0], ['A0000000B'])
        self.assertEqual(filings.load_cusip_ct(), {'A0000000B': 'NEW'})

    def test_a_fund_that_cannot_be_continued_gets_its_whole_history(self):
        os.remove('data/historical/B.csv')  # so its prices come from the filings, the oldest ones included
        self.backtest(self.silent_fund)
        self.backtest(self.fund)
        truth = backtester.read_series(self.fund)
        truth[:'2024-05-01'].drop(pd.Timestamp('2023-11-13', tz='UTC')).to_csv(  # the day the replay would start
            backtester.series_path(self.fund), index_label='date')
        self.closes = self.closes.drop(columns='B')
        with patch.object(filings, '_ask_openfigi', return_value={}):
            self.run_incremental()
        pd.testing.assert_frame_equal(backtester.read_series(self.fund), truth)

    def test_a_fund_whose_first_filing_was_not_out_yet_gets_its_whole_history(self):
        self.backtest(self.fund)
        truth = backtester.read_series(self.fund)
        truth[:'2020-05-01'].to_csv(backtester.series_path(self.fund), index_label='date')
        self.run_incremental()
        pd.testing.assert_frame_equal(backtester.read_series(self.fund), truth)

    def test_a_fund_that_stopped_filing_is_closed(self):
        results = self.backtest(self.silent_fund)
        last_filed = pd.Timestamp('2021-12-31', tz='UTC') + pd.Timedelta(days=44)
        last_day = backtester.read_series(self.silent_fund)['PortfolioValue_copy'].dropna().index[-1]
        self.assertLessEqual(last_day, last_filed + backtester.MAX_FILING_AGE)
        self.assertEqual(results['end_date_copy'], f'{last_day:%Y-%m-%d}')  # the site's filter needs it

    def test_the_last_weeks_of_a_fund_that_stopped_filing_are_added_without_starting_over(self):
        self.backtest(self.fund)
        self.backtest(self.silent_fund)
        truth = backtester.read_series(self.silent_fund)
        # By then the original series is over, but the copied ones still have three weeks to go.
        truth[:'2022-08-10'].to_csv(backtester.series_path(self.silent_fund), index_label='date')
        with patch.object(incremental, 'backtest_hedge_fund', side_effect=AssertionError('started over')):
            self.run_incremental()
        pd.testing.assert_frame_equal(backtester.read_series(self.silent_fund), truth)

    def test_a_finished_fund_stays_finished_if_it_changed_an_older_report_last(self):
        # 200 days after this is a Saturday, so the series ends the day before.
        self.file(self.silent_fund, pd.Timestamp('2021-12-31'), pd.Timestamp('2022-02-15'), [('A', 100)])
        path = f'sec/past_allocations/{self.silent_fund}/2021-09-30.csv'
        before = pd.read_csv(path)
        self.file(self.silent_fund, pd.Timestamp('2021-09-30'), pd.Timestamp('2022-03-10'), [('B', 50)])
        pd.concat([before, pd.read_csv(path)]).to_csv(path, index=False)
        self.backtest(self.silent_fund)
        with open('top_funds.json', 'w') as f:
            json.dump({self.silent_fund: {'name': 'Silent'}}, f)
        with patch.object(incremental, 'fetch_closes', side_effect=AssertionError('still in the queue')):
            incremental.run_incremental_backtests()

    def test_a_fund_that_reports_no_holdings_is_in_cash(self):
        for report, filed in (('2021-03-31', '2021-05-14'), ('2022-03-31', '2022-05-16'), ('2022-06-30', '2022-08-15')):
            with open(f'sec/past_allocations/{self.silent_fund}/{report}.csv', 'w') as f:
                f.write('ticker,nameOfIssuer,cusip,value,shares,allocation_percent,filingDate\n'
                        f'N/A,NONE,000000000,0.0,0,,{filed}\n')
        self.backtest(self.fund)
        self.backtest(self.silent_fund)
        truth = backtester.read_series(self.silent_fund)
        copied, original = (truth[f'PortfolioValue_{name}'].dropna() for name in ('copy', 'fund'))
        for series, start, end, last in ((copied, '2021-05-14', '2021-08-13', '2022-05-16'),
                                         (original, '2021-03-31', '2021-06-30', '2022-03-31')):
            with self.subTest(start=start):
                self.assertEqual(series[start:end].nunique(), 1)
                self.assertTrue((series[:start].diff().dropna() != 0).all())
                self.assertTrue((series[end:].diff().dropna()[1:] != 0).all())
                self.assertEqual(f'{series.index[-1]:%Y-%m-%d}', last)
        for known in ('2021-05-10', '2021-07-01', '2021-10-01', '2022-04-15', '2022-05-10'):
            truth[:known].to_csv(backtester.series_path(self.silent_fund), index_label='date')
            with self.subTest(known=known), \
                    patch.object(incremental, 'backtest_hedge_fund', side_effect=AssertionError('started over')):
                self.run_incremental()
                updated = backtester.read_series(self.silent_fund)
                self.assertTrue(updated.index.equals(truth.index))
                self.assertLess(float((updated / truth - 1).abs().max().max()), 1e-6)

    def test_a_fund_starts_over_after_a_long_hole(self):
        self.backtest(self.silent_fund)
        self.file(self.silent_fund, pd.Timestamp('2024-03-31'), pd.Timestamp('2024-05-14'), [('B', 100)])
        self.run_incremental()
        values = backtester.read_series(self.silent_fund)
        self.assertEqual(f"{values['PortfolioValue_copy'].first_valid_index():%Y-%m-%d}", '2024-05-14')
        self.assertEqual(f'{values.index[-1]:%Y-%m-%d}', '2024-06-28')

    def test_overdue_and_split_filings(self):
        cik = '0000000003'
        same_day = pd.Timestamp('2021-05-14')
        self.file(cik, pd.Timestamp('2020-12-31'), same_day, [('A', 100)])
        self.file(cik, pd.Timestamp('2021-03-31'), same_day, [('B', 30), ('B', 30), ('C', 40)])
        self.file(cik, pd.Timestamp('2020-09-30'), pd.Timestamp('2021-06-01'), [('A', 100)])
        found = backtester.read_filings(cik)
        prices = backtester.load_prices(backtester.tickers_in(found))
        copy, scaled, original = backtester.allocate(found, prices).values()
        self.assertEqual([f'{d:%Y-%m-%d}' for d in copy.index], ['2021-05-14'])  # the newest report wins
        self.assertEqual({t: round(w, 6) for t, w in copy.iloc[0].items() if w}, {'B': .6, 'C': .4})
        self.assertEqual(len(original), 3)

    def test_holdings_that_were_added_later_are_copied_from_then_on(self):
        cik = '0000000003'

        def add(report, filed, rows):
            path = f'sec/past_allocations/{cik}/{report}.csv'
            before = pd.read_csv(path)
            self.file(cik, pd.Timestamp(report), pd.Timestamp(filed), rows)
            pd.concat([before, pd.read_csv(path)]).to_csv(path, index=False)
        self.file(cik, pd.Timestamp('2021-03-31'), pd.Timestamp('2021-05-14'), [('A', 15), ('B', 10)])
        add('2021-03-31', '2021-06-30', [('B', 15), ('C', 10)])
        self.file(cik, pd.Timestamp('2021-06-30'), pd.Timestamp('2021-08-13'), [('D', 100)])
        add('2021-03-31', '2021-09-01', [('E', 50)])  # by then the copied portfolio is the next one
        found = backtester.read_filings(cik)
        tables = backtester.allocate(found, backtester.load_prices(backtester.tickers_in(found)))
        weights = {name: {f'{day:%Y-%m-%d}': {t: round(w, 6) for t, w in row.items() if w}
                          for day, row in tables[name].iterrows()} for name in ('copy', 'fund')}
        self.assertEqual(weights['copy'], {'2021-05-14': {'A': .6, 'B': .4}, '2021-06-30': {'A': .3, 'B': .5, 'C': .2},
                                           '2021-08-13': {'D': 1}})
        self.assertEqual(weights['fund'], {'2021-03-31': {'A': .15, 'B': .25, 'C': .1, 'E': .5},
                                           '2021-06-30': {'D': 1}})


class FilingPriceTests(QuietTest):
    def prices(self, *funds):
        '''Quarter-end prices of one security from (price, shares) per quarter for each fund.'''
        shutil.rmtree('sec/past_allocations', ignore_errors=True)
        for n, quarters in enumerate(funds):
            os.makedirs(f'sec/past_allocations/{n}')
            for report, (price, shares) in zip(pd.date_range('2020-03-31', periods=9, freq='QE'), quarters):
                pd.DataFrame({'cusip': ['A0000000A'], 'value': [price * shares], 'shares': [shares],
                              'filingDate': [f'{report:%Y-%m-%d}']}).to_csv(
                    f'sec/past_allocations/{n}/{report:%Y-%m-%d}.csv', index=False)
        return filing_prices.quarter_end_prices().round(3).tolist()

    def test_splits_are_adjusted_and_ordinary_trades_are_not(self):
        steady, trader = [(100, 5000), (110, 5000), (55, 10000)], [(100, 9000), (110, 18000), (55, 27000)]
        self.assertEqual(self.prices(steady, steady, trader), [100, 110, 110])

    def test_a_crash_is_not_a_split(self):
        self.assertEqual(self.prices([(100, 5000), (50, 5000)], [(100, 9000), (50, 9000)]), [100, 50])

    def test_a_split_in_a_quarter_with_a_large_rise_is_found(self):
        funds = [[(100, 5000 + 400 * n), (75, 2 * (5000 + 400 * n) + 300 * n)] for n in range(8)]
        self.assertEqual(self.prices(*funds), [100, 150])

    def test_funds_that_buy_while_the_price_falls_are_not_a_split(self):
        funds = [[(100, 5000), (72, 5000 + 400 * n)] for n in range(1, 12)]
        self.assertEqual(self.prices(*funds), [100, 72])

    def test_prices_under_a_code_that_has_ended_are_ignored(self):
        def prices_if_one_of_six_goes_on(*later):
            one = [(100, 30_000), (110, 30_000), *later]
            return self.prices(*[[(100, 5000), (110, 5000)]] * 5, one)
        self.assertEqual(prices_if_one_of_six_goes_on((110, 0), (130, 30_000)), [100, 110])
        self.assertEqual(prices_if_one_of_six_goes_on((440, 30_000), (450, 30_000)), [100, 110])
        self.assertEqual(prices_if_one_of_six_goes_on((150, 30_000)), [100, 110, 150])  # the price of a takeover
        self.assertEqual(prices_if_one_of_six_goes_on((11, 30_000), (2, 30_000)), [100, 110, 11, 2])  # bankrupt

    def test_a_mistake_in_one_quarter_is_smoothed(self):
        self.assertEqual(self.prices([(100, 5000), (900, 6000), (100, 7000)]), [100, 100, 100])

    def test_a_change_of_unit_is_not_a_change_in_price(self):
        self.assertEqual(self.prices([(100, 5000), (110_000, 5000), (120, 5000)]), [100, 110, 120])

    def test_tickers_with_the_wrong_prices_are_found(self):
        wave, other = 50 + 20 * np.sin(np.arange(24)), 30 + 20 * np.cos(3 * np.arange(24))
        growth = 1.1 ** np.arange(24)
        cases = {'FAILED000': (wave[:8], other[:8], True),  # the ticker belongs to another company today
                 'LISTED000': (wave, wave * 1.01 ** np.arange(24), False),
                 'MIXED_UP0': (wave, other, True),
                 'NEWLY_L00': (wave[16:], other[16:], False),  # nobody else can have the ticker yet
                 'PAYS_LONG': (wave, wave * growth, True),
                 'PAYS_MUCH': (wave[:8], (wave * growth)[:8], False),  # a few funds do
                 'RISES_LES': (wave[:8], (wave / growth)[:8], True),
                 'TOO_SHORT': (wave[:3], other[:3], False)}
        ends = pd.date_range('2001-03-31', periods=24, freq='QE', tz='UTC')
        days = ends - pd.Timedelta(days=2)  # the last trading day before
        filed, closes = {}, {}
        for cusip, (own, yahoo, _) in cases.items():
            when = slice(-len(own), None) if cusip == 'NEWLY_L00' else slice(len(own))
            filed[cusip], closes['T' + cusip] = pd.Series(own, ends[when]), pd.Series(yahoo, days[when])
        filed = pd.concat(filed, names=['cusip', 'report'])
        found = filing_prices.unusable_tickers(filed, pd.DataFrame(closes), {cusip: 'T' + cusip for cusip in cases})
        self.assertEqual(found, [cusip for cusip, (_, _, wrong) in cases.items() if wrong])

    def test_the_path_between_two_quarter_ends_follows_the_market(self):
        market = pd.Series([10., 12, 11, 12, 13, 14], index=pd.date_range('2020-03-30', periods=6, tz='UTC'))
        ends = pd.Series([50., 60], index=market.index[[1, 3]])
        path = filing_prices.daily_prices(ends, market)
        self.assertTrue(np.isnan(path.iloc[0]))
        self.assertAlmostEqual(path.iloc[2], 11 * np.sqrt(50 / 12 * 60 / 12))
        np.testing.assert_allclose(path.iloc[[1, 3, 4, 5]], [50, 60, 60, 60])


class BenchmarkTests(QuietTest):
    def test_the_index_is_saved_up_to_yesterday_and_kept_when_yahoo_has_none(self):
        os.mkdir('sec')
        today = pd.Timestamp.now(tz='UTC').tz_localize(None).normalize()
        days = [today - pd.Timedelta(days=n) for n in (3, 1, 0)]
        closes = pd.DataFrame({data_downloader.BENCHMARK_TOTAL_RETURN: [100, 101.004, 90]}, index=days)
        with patch.object(data_downloader, 'fetch_closes', return_value=closes):
            data_downloader.update_benchmark()
        with patch.object(data_downloader, 'fetch_closes', return_value=pd.DataFrame()):
            self.assertIsNone(data_downloader.update_benchmark())
        with open(data_downloader.BENCHMARK_PATH) as f:
            self.assertEqual(f.read().splitlines(), ['date,SP500_total_return', f'{days[0]:%Y-%m-%d},100.00',
                                                     f'{days[1]:%Y-%m-%d},101.00'])


class PriceTests(unittest.TestCase):
    def test_splits_that_yahoo_did_not_apply_everywhere(self):
        days = pd.DatetimeIndex(['2025-12-30', '2025-12-31', '2026-01-02', '2026-10-13', '2026-10-14'],
                                tz='America/New_York')
        for split, prices, expected in (
                (1 / 20, [1.43, 1.39, 28, 13.2, 12.6], [28.6, 27.8, 28, 13.2, 12.6]),
                (2, [99, 100, 51, 60, 61], [49.5, 50, 51, 60, 61]),
                (1 / 20, [28.6, 27.8, 28, 13.2, 12.6], [28.6, 27.8, 28, 13.2, 12.6]),  # applied everywhere
                (1 / 20, [5.1, 5, 35, 13.2, 12.6], [5.1, 5, 35, 13.2, 12.6]),  # good news on the first day
                (1 / 25, [0.14, 0.13, 0.13, 0.131, 2.54], [3.5, 3.25, 3.25, 3.275, 2.54]),
                (1 / 25, [0.14, 0.13, 0.13, 2.7, 2.54], [3.5, 3.25, 3.25, 2.7, 2.54]),  # a day too early
                (2, [99, 100, 101, 100, 52], [99, 100, 101, 100, 52]),  # bad news
                (0, [1.43, 1.39, 28, 13.2, 12.6], [1.43, 1.39, 28, 13.2, 12.6])):
            answer = pd.DataFrame({'Close': prices, 'Stock Splits': [0, 0, 0, 0, split]}, index=days)
            with self.subTest(split=split, prices=prices), patch.object(data_downloader.yf, 'Ticker') as ticker:
                ticker.return_value.history.return_value = answer
                closes = data_downloader._closes_for('SKIN', '1999-01-01', None, MagicMock(), print)
                np.testing.assert_allclose(closes, expected)
                self.assertEqual((closes.name, closes.index[2]), ('SKIN', pd.Timestamp('2026-01-02')))


    def test_split_days_without_the_split(self):
        days = pd.bdate_range('2024-06-17', periods=9, tz='America/New_York')
        normal = [17.5, 17, 16.8, 16.6, 16.1, 16, 15.9, 16.5, 16.4]
        for wrong in ([4], [4, 5, 6], []):
            prices = [price / 12 if n in wrong else price for n, price in enumerate(normal)]
            data = pd.DataFrame({'Close': prices, 'Stock Splits': [0, 0, 0, 0, 1 / 12, 0, 0, 0, 0]}, index=days)
            with self.subTest(wrong=wrong), patch.object(data_downloader.yf, 'Ticker') as ticker:
                ticker.return_value.history.return_value = data
                closes = data_downloader._closes_for('TECX', '1999-01-01', None, MagicMock(), print)
                np.testing.assert_allclose(closes, normal)
        # MicroCloud Hologram did rise twelvefold three days after its split.
        data['Close'] = [1656, 1608, 1544, 1464, 1360, 1208, 1250, 14400, 22960]
        with patch.object(data_downloader.yf, 'Ticker') as ticker:
            ticker.return_value.history.return_value = data
            closes = data_downloader._closes_for('HOLO', '1999-01-01', None, MagicMock(), print)
        np.testing.assert_allclose(closes, data['Close'])


class WalkForwardTests(unittest.TestCase):
    days = pd.bdate_range('2005-01-03', '2020-06-30', tz='UTC')

    def setUp(self):
        moves = 1 + np.random.default_rng(0).normal(.0008, .008, len(self.days))
        self.fund = pd.Series(1e6 * moves.cumprod(), index=self.days)

    def test_no_day_is_lost_at_a_rebalance(self):
        ciks = [f'{i:010d}' for i in range(walk_forward.MIN_QUALIFYING_FUNDS_AT_START)]
        values, quarters = walk_forward.simulate({c: self.fund for c in ciks}, {c: c for c in ciks})
        self.assertGreater(len(quarters), 15)
        self.assertAlmostEqual(values.iloc[-1] / values.iloc[0],
                               self.fund.iloc[-1] / self.fund[values.index[0]], places=9)

    def test_a_gap_in_the_data_does_not_repeat_a_rebalance_day(self):
        calendar = self.days[(self.days < '2015-01-30') | (self.days > '2015-08-20')]
        days = walk_forward.rebalance_days(calendar)
        self.assertEqual(len(days), len(set(days)))

    def test_only_funds_that_still_file_can_be_picked(self):
        day = pd.Timestamp('2019-05-15', tz='UTC')
        picked = walk_forward.qualifying_funds({'active': self.fund, 'gone': self.fund[:'2019-01-01']}, day)
        self.assertEqual([cik for cik, _ in picked], ['active'])

    def test_picks_do_not_depend_on_the_future(self):
        day = pd.Timestamp('2019-05-15', tz='UTC')
        crashed = self.fund.copy()
        crashed[day + pd.Timedelta(days=1):] *= .01
        self.assertEqual(walk_forward.qualifying_funds({'x': self.fund}, day),
                         walk_forward.qualifying_funds({'x': crashed}, day))


if __name__ == '__main__':
    unittest.main()

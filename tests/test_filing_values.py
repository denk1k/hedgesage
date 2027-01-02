import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import fetch_hedge_fund_allocations as fetch  # noqa: E402
import filing_values  # noqa: E402

CODES = ['002824100', '025816109', '00206R102', '594918104', '30231G102', '931142103']
PRICES = pd.Series([50., 40, 30, 25, 60, 45], index=CODES)


def holdings(shares, values=None):
    rows = pd.DataFrame({'shares': shares}, index=CODES[:len(shares)], dtype=float)
    rows['value'] = rows['shares'] * PRICES.reindex(rows.index)
    for code, value in (values or {}).items():
        rows.loc[code, 'value'] = value
    return rows


class RepairedValuesTests(unittest.TestCase):
    shares = [1000, 2000, 3000, 4000, 5000]
    right = [50_000, 80_000, 90_000, 100_000, 300_000]
    before = holdings([1100, 1900, 3000, 4100, 5000])

    def check(self, rows, earlier=None, prices=PRICES, prices_then=None):
        return [round(v) for v in filing_values.repaired_values(rows, prices, earlier, prices_then)]

    def test_right_values_stay(self):
        self.assertEqual(self.check(holdings(self.shares)), self.right)
        self.assertEqual(self.check(holdings(self.shares), self.before), self.right)

    def test_a_value_with_a_digit_too_many_or_in_another_unit(self):
        for factor in (10, 100, 1000):
            with self.subTest(factor=factor):
                self.assertEqual(self.check(holdings(self.shares, {'594918104': 100_000 * factor})), self.right)

    def test_a_value_without_its_first_digit(self):
        rows = holdings([1000, 2000, 3000, 4000, 205_678], {'30231G102': 2_340_680})
        self.assertEqual(self.check(rows), [*self.right[:4], 12_340_680])
        for value in (1_340_680, 2_240_680):  # another mistake: then nobody knows which number is wrong
            with self.subTest(value=value):
                rows.loc['30231G102', 'value'] = value
                self.assertEqual(self.check(rows)[4], value)

    def test_values_in_thousands_stay_in_thousands(self):
        rows = holdings(self.shares, {'594918104': 1_000_000})
        rows['value'] /= 1000
        self.assertEqual(self.check(rows), [50, 80, 90, 100, 300])

    def test_the_last_filing_shows_whether_the_value_or_the_number_of_shares_is_wrong(self):
        shares_wrong = holdings([1000, 2000, 3000, 4, 5000], {'594918104': 100_000})
        self.assertEqual(self.check(shares_wrong, self.before), self.right)
        self.assertEqual(self.check(shares_wrong), [50_000, 80_000, 90_000, 100, 300_000])  # the safer guess
        for value in (100, 10_000, 731_234):  # too low, and too high by any factor
            with self.subTest(value=value):
                value_wrong = holdings(self.shares, {'594918104': value})
                self.assertEqual(self.check(value_wrong, self.before), self.right)
                self.assertEqual(self.check(value_wrong)[3], value)

    def test_a_value_that_is_far_too_low(self):
        for shares, value, repaired in ((8000, 200, 200_000), (8000, 20_000, 20_000), (80_000, 2000, 2000)):
            with self.subTest(shares=shares, value=value):
                rows = holdings([1000, 2000, 3000, shares, 5000], {'594918104': value})
                self.assertEqual(self.check(rows, self.before)[3], repaired)
        # If the other numbers of shares are in thousands, the value is right.
        before = holdings([100_000, 200_000, 300_000, 400_000, 500_000])
        rows = holdings([100, 200, 300, 900_000, 500], {'594918104': 22_500})
        self.assertEqual(self.check(rows, before), [5000, 8000, 9000, 22_500, 30_000])

    def test_a_value_in_dollars_in_a_filing_in_another_unit(self):
        rows = holdings(self.shares)
        for unit in (10, 1000):
            with self.subTest(unit=unit):
                values = self.check(rows.assign(value=rows['value'] * [unit, unit, unit, 1, unit]))
                self.assertEqual(values, [value * unit for value in self.right])
        # The number of shares can also be the face value of a preferred stock, which costs more than 1,000 dollars.
        rows.loc['594918104', 'value'] = 4000 * 1100
        prices = PRICES.replace({25: 1100})
        self.assertEqual(self.check(rows.assign(value=rows['value'] * [1000, 1000, 1000, 1, 1000]), prices=prices)[3],
                         4_400_000)

    def test_a_missing_value(self):
        rows = holdings(self.shares, {'594918104': 0})
        self.assertEqual(self.check(rows, self.before), self.right)
        self.assertEqual(self.check(rows)[3], 0)
        self.assertEqual(self.check(rows, self.before, PRICES.drop('594918104'))[3], 0)  # perhaps it is worthless now

    def test_a_security_that_no_other_fund_holds_is_compared_with_the_last_filing(self):
        others = PRICES.drop('594918104')
        rows = holdings(self.shares, {'594918104': 100_000_000})
        self.assertEqual(self.check(rows, prices=others)[3], 100_000_000)
        self.assertEqual(self.check(rows, self.before, others), self.right)
        for shares, times, before in ((4000, 10, self.before), (40_000, 1000, self.before),
                                      (4000, 1000, self.before.replace({4100 * 25: 4100 * 0.005}))):
            with self.subTest(shares=shares, times=times):
                price = (before['value'] / before['shares'])['594918104']
                rows = holdings([1000, 2000, 3000, shares, 5000], {'594918104': shares * price * times})
                self.assertEqual(self.check(rows, before, others)[3], round(shares * price * times))

    def test_a_last_filing_with_many_bonds_at_prices_in_percent(self):
        bonds = pd.DataFrame({'shares': 50_000., 'value': 50_000 * 110.}, index=['595112AY9', '458140AD2', '80004CAF8'])
        before, others = pd.concat([self.before, bonds]), PRICES.drop('594918104')
        self.assertEqual(self.check(holdings(self.shares), before, others, others), self.right)

    def test_a_mistake_that_a_fund_makes_twice(self):
        rows = holdings(self.shares, {'594918104': 100_000_000})
        self.assertEqual(self.check(rows, rows, prices_then=PRICES), self.right)

    def test_the_price_of_another_security(self):
        rows = holdings(self.shares, {'594918104': 731_234})
        self.assertEqual(self.check(rows, rows, prices_then=PRICES)[3], 731_234)

    def test_a_split(self):
        then = PRICES.replace({25: 250})
        before = holdings([1000, 2000, 3000, 400, 5000], {'594918104': 100_000})
        with self.subTest('the old number of shares and the old price'):
            self.assertEqual(self.check(before, before, prices_then=then), self.right)
        with self.subTest('the new number of shares, but the old price'):
            rows = holdings(self.shares, {'594918104': 1_000_000})
            self.assertEqual(self.check(rows, before, prices_then=then), self.right)

    def test_a_share_that_costs_far_too_much(self):
        rows = holdings(self.shares, {'594918104': 4000 * 1755})
        self.assertEqual(self.check(rows), self.right)
        with self.subTest('the number of shares is missing'):
            rows = holdings([1000, 2000, 3000, 1, 5000], {'594918104': 100_000})
            self.assertEqual(self.check(rows), self.right)
        with self.subTest('class A shares under the code of class B'):
            rows, prices = (x.rename(index={'594918104': '084670702'}) for x in (rows, PRICES))
            rows.loc['084670702'] = {'shares': 40, 'value': 4_000_000}
            self.assertEqual(self.check(rows, prices=prices)[3], 4_000_000)

    def bonds(self, numbers, prices, earlier=None):
        '''The repaired values of some bonds. No other fund holds the fourth one.'''
        known = pd.concat([PRICES, pd.Series({'595112AY9': 1.1, '458140AD2': 0.9, '80004CAF8': 1.3})])
        codes = [*known.index[len(PRICES):], '345370CN8'][:len(numbers)]
        rows, before = (x and pd.concat([holdings(self.shares), pd.DataFrame(
            {'shares': x[0], 'value': np.multiply(*x)}, index=codes, dtype=float)])
            for x in ((numbers, prices), earlier))
        return self.check(rows, before, known, known)[len(self.shares):]

    def test_bonds(self):
        with self.subTest('the face value in dollars, the price in percent'):
            self.assertEqual(self.bonds([50_000], [110]), [55_000])
        with self.subTest('the same for a bond that no other fund holds'):
            self.assertEqual(self.bonds([50_000, 20_000, 7_000, 9_500], [110, 90, 130, 75]),
                             [55_000, 18_000, 9_100, 7_125])
        with self.subTest('only one of them'):
            self.assertEqual(self.bonds([50_000, 20_000, 7_700], [1.1, 0.9, 130]), [55_000, 18_000, 10_010])
        with self.subTest('the price is an old one, or nobody else holds the bond'):
            self.assertEqual(self.bonds([50_000, 20_000, 7_000, 9_000], [200, 0.9, 1.3, 75]),
                             [55_000, 18_000, 9_100, 6_750])
        with self.subTest('the same if the value is far larger than every other position'):
            self.assertEqual(self.bonds([900_000, 20_000], [200, 0.2]), [990_000, 4_000])
            self.assertEqual(self.bonds([7_000, 20_000], [200, 0.2]), [1_400_000, 4_000])
        with self.subTest('face values that are not round, but that make the bonds most of the portfolio'):
            self.assertEqual(self.bonds([50_100, 20_200, 7_700], [110, 90, 130]), [55_110, 18_180, 10_010])

    def test_bonds_with_another_number_than_the_face_value_in_dollars(self):
        with self.subTest('hundreds of dollars'):
            self.assertEqual(self.bonds([501, 202, 77], [110, 90, 130]), [55_110, 18_180, 10_010])
        with self.subTest('thousands of dollars'):
            self.assertEqual(self.bonds([50, 20, 7], [1100, 900, 1300]), [55_000, 18_000, 9_100])
            self.assertEqual(self.bonds([50, 20, 7], [11_000, 900, 1300]), [55_000, 18_000, 9_100])
            self.assertEqual(self.bonds([51, 20_000], [1100, 0.9], earlier=([50, 20_000], [1050, 0.9])), [56_100, 18_000])
            self.assertEqual(self.bonds([5_000, 20_000], [1100, 0.9], earlier=([5, 20_000], [1100, 0.9])),
                             [5_500_000, 18_000])
        with self.subTest('dollars, but 1,000 times the value of the filing before'):
            self.assertEqual(self.bonds([51_000, 20_000], [1100, 0.9], earlier=([50_000, 20_000], [1.05, 0.9])),
                             [56_100, 18_000])
            bond = pd.DataFrame({'shares': 5000, 'value': 5_500_000}, index=['595112AY9'])
            rows, prices = pd.concat([holdings(self.shares), bond]), pd.concat([PRICES, pd.Series({'595112AY9': 1.1})])
            before = rows.assign(value=rows['value'] / 1000)  # all of the filing before was in another unit
            self.assertEqual(self.check(rows, before, prices, prices)[-1], 5_500_000)
        with self.subTest('thousands of dollars, and the filing before had the mistake'):
            self.assertEqual(self.bonds([51, 20_000], [1100, 0.9], earlier=([50, 20_000], [1.05, 0.9])), [56_100, 18_000])
        with self.subTest('the number of shares that the fund would get for them'):
            self.assertEqual(self.bonds([501, 202, 77], [14.7, 34.5, 130]), [7_365, 6_969, 10_010])
        with self.subTest('the filing before had the face value'):
            self.assertEqual(self.bonds([50_000], [110], earlier=([5_000_000], [1.1])), [5_500_000])
            self.assertEqual(self.bonds([50_000, 20_000], [200, 0.9], earlier=([5_000_000, 20_000], [1.1, 0.9])),
                             [10_000_000, 18_000])
        with self.subTest('shares of the company under the code of its bond'):
            prices = pd.concat([PRICES, pd.Series({'595112AY9': 1.1, '595112103': 48.5})])
            bond = pd.DataFrame({'shares': 90_000, 'value': 90_000 * 48.5}, index=['595112AY9'])
            rows = pd.concat([holdings(self.shares), bond])
            self.assertEqual(self.check(rows, prices=prices)[-1], 90_000 * 48.5)
            self.assertEqual(self.check(rows, prices=prices[:-1])[-1], 99_000)
        with self.subTest('only one bond is far larger than every other position'):
            self.assertEqual(self.bonds([501, 202, 77_770], [110, 90, 130]), [55_110, 18_180, 101_101])

    def test_filings_with_useless_numbers_of_shares_stay_as_they_are(self):
        rows = holdings(self.shares)
        rows['shares'] = [7, 800, 9, 90_000, 30]
        self.assertEqual(self.check(rows), self.right)


    def test_the_codes_of_bonds(self):
        rows = pd.DataFrame(index=['595112AY9', '002824100', '00B3BQMF6', '46434VBG4'])
        self.assertEqual(filing_values._bonds(rows).tolist(), [True, False, False, False])

    def test_the_unit_of_a_filing(self):
        bonds = pd.DataFrame({'shares': 50., 'value': 50 * 1100.}, index=['595112AY9', '458140AD2', '80004CAF8'])
        known = pd.concat([PRICES, pd.Series(1.1, index=bonds.index)])
        shares = [10 * number for number in self.shares]
        for shares, times, factor in ((shares, 1000, 0.001), (shares, 0.001, 1000), (shares, 1, 1),
                                      (shares[:3], 1000, 0.001), (shares[:3], 1100, 1), (shares[:2], 1000, 1),
                                      ([], 1, 1), (self.shares, 1000, 1)):  # the numbers of shares are in thousands
            with self.subTest(shares=shares, times=times):
                rows = holdings(shares)
                rows = pd.concat([rows.assign(value=rows['value'] * times), bonds])
                self.assertAlmostEqual(filing_values._to_dollars(rows, known), factor)


class RepairQuarterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for module in (filing_values, fetch):
            change = patch.object(module, 'PAST_ALLOCATIONS_DIR', folder.name)
            change.start()
            self.addCleanup(change.stop)

    def store(self, filings):
        '''One file per filing. Every fund lists the fourth security on two rows, as if two managers held it.'''
        for n, rows in enumerate(filings):
            rows = rows.rename_axis('cusip').reset_index().assign(
                ticker='X', nameOfIssuer='NAME', filingDate='2005-02-14', reportDate='2004-12-31',
                accessionNumber='0000000000-05-000001')
            parts = [rows[3:4].assign(value=rows['value'][3] * part, shares=rows['shares'][3] * part)
                     for part in (0.25, 0.75)]
            rows = pd.concat([rows[:3], *parts, rows[4:]])
            rows['allocation_percent'] = rows['value'] / rows['value'].sum() * 100
            path = Path(fetch.past_allocation_path(str(n), '2004-12-31'))
            path.parent.mkdir()
            rows[fetch.COLUMNS + ['filingDate', 'reportDate', 'accessionNumber']].to_csv(path, index=False)
            yield path

    def repair(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            changed = filing_values.repair_values(['2004-12-31'])
            self.assertEqual(filing_values.repair_values(['2004-12-31']), set())
        return changed, output.getvalue()

    def test_the_stored_file_is_corrected(self):
        paths = list(self.store([holdings([1000 + n, 2000, 3000, 4000, 5000],
                                          {'594918104': 100_000 * (1000 if n == 4 else 1)}) for n in range(5)]))
        filing = pd.read_csv(paths[4], dtype={'cusip': str})
        without_a_code = filing[:1].assign(cusip='000000000', value=7000)
        pd.concat([filing, without_a_code]).to_csv(paths[4], index=False)
        before = [path.read_text() for path in paths]
        changed, output = self.repair()
        self.assertEqual(changed, {'0000000004'})
        self.assertIn('0000000004 2004-12-31: corrected NAME (594918104) from 100,000,000 to 100,000', output)
        self.assertEqual([path.read_text() for path in paths[:4]], before[:4])
        repaired = pd.read_csv(paths[4], dtype={'cusip': str})
        self.assertEqual(repaired[repaired['cusip'] == '594918104']['value'].round().tolist(), [75_000, 25_000])
        self.assertEqual(repaired[repaired['cusip'] == '000000000']['value'].tolist(), [7000])
        self.assertAlmostEqual(repaired['allocation_percent'].sum(), 100)
        self.assertEqual(repaired['accessionNumber'].unique().tolist(), ['0000000000-05-000001'])

    def test_a_filing_with_value_and_number_of_shares_swapped(self):
        right = holdings([1_000_000, 2_000_000, 3_000_000, 4_000_000, 5_000_000])
        swapped = right.rename(columns={'value': 'shares', 'shares': 'value'})
        # The same in thousands of dollars: the numbers of shares were then multiplied by 1,000 when they were read.
        in_thousands = swapped.assign(value=swapped['value'] * 1000, shares=swapped['shares'] / 1000)
        paths = list(self.store([right] * 4 + [swapped, in_thousands]))
        changed, output = self.repair()
        self.assertEqual(changed, {'0000000004', '0000000005'})
        self.assertIn('0000000004 2004-12-31: corrected the whole filing', output)
        right, *repaired = [pd.read_csv(path, dtype={'cusip': str}).sort_values(['cusip', 'shares'])
                            for path in (paths[0], *paths[4:])]
        for filing in repaired:
            self.assertEqual(filing['cusip'].tolist(), right['cusip'].tolist())
            np.testing.assert_allclose(*(f[['value', 'shares', 'allocation_percent']] for f in (filing, right)))

    def test_a_filing_with_the_prices_in_the_place_of_the_values(self):
        paths = list(self.store([holdings([1000, 2000, 3000, 4000, 5000])] * 5))
        filing = pd.read_csv(paths[4], dtype={'cusip': str})
        filing.assign(value=filing['cusip'].map(PRICES) * 1000).to_csv(paths[4], index=False)
        changed, output = self.repair()
        self.assertEqual(changed, {'0000000004'})
        self.assertIn('0000000004 2004-12-31: corrected the whole filing', output)
        found, wanted = (pd.read_csv(path).sort_values(['cusip', 'shares'])[['value', 'shares', 'allocation_percent']]
                         for path in (paths[4], paths[0]))
        np.testing.assert_allclose(found, wanted)

    def test_a_filing_in_another_unit(self):
        right = holdings([10_000, 20_000, 30_000, 40_000, 50_000])
        paths = list(self.store([right] * 4 + [right.assign(value=right['value'] * factor) for factor in (
            1000, 0.001, [1000, 1000, 1000, 1, 1000], 10)]))
        changed, output = self.repair()
        # 10 times: that can also be the number of shares.
        self.assertEqual(changed, {'0000000004', '0000000005', '0000000006'})
        self.assertIn('0000000005 2004-12-31: corrected the whole filing', output)
        for path in paths[4:7]:
            found, wanted = (pd.read_csv(p).sort_values(['cusip', 'shares'])[['value', 'shares']] for p in (path, paths[0]))
            np.testing.assert_allclose(found, wanted)


if __name__ == '__main__':
    unittest.main()

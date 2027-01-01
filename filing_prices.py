'''
Quarter-end prices taken from the 13F filings themselves.

Yahoo removes the history of a company once it is delisted. With Yahoo alone, everything that was
taken over or went bankrupt since is missing: about a third of what the funds held in 2010 and a
tenth of what they held in 2022. But every row of a filing has a value and a number of shares, so
together the filings know the price of everything they list at the end of each quarter.
'''
import concurrent.futures
import glob
import os

import numpy as np
import pandas as pd

from fetch_hedge_fund_allocations import NO_CUSIP, PAST_ALLOCATIONS_DIR, normalize_cusip

# Values used to be filed in thousands of dollars, so the price of a smaller position is too rough.
MIN_VALUE = 50_000
SPLITS = [1.2, 1.25, 4 / 3, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100]
SPLITS += [1 / split for split in SPLITS]
# If fewer funds than this report a security in two quarters in a row, a larger change is taken for a mistake, and so
# is one of 4 times up and down again.
ENOUGH_FUNDS, LARGEST_RISE, LARGEST_FALL = 3, np.log(8), np.log(1 / 200)


def _fund_prices(job):
    '''Price of every stock in every filing of one fund, and the changes since the filing before.'''
    folder, since = job
    found, before, before_report = [], None, None
    for path in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        report = pd.Timestamp(os.path.basename(path)[:-4])
        if report < since or not report.is_quarter_end:
            continue
        rows = pd.read_csv(path, usecols=['cusip', 'value', 'shares'], dtype={'cusip': str})
        # Codes with letters there belong to bonds, and zeros stand for everything that was filed without one.
        rows = rows[rows['cusip'].str[6:8].str.isdigit() & (rows['cusip'] != NO_CUSIP)]
        rows = rows.groupby('cusip').sum()
        rows = rows[(rows['value'] > 0) & (rows['shares'] > 0)]
        # Values of filings made in 2023 to 2025 were stored 1,000 times too high, and some filers use the
        # wrong unit. Half of a fund's stocks costing more than $1,000 or less than 30 cents gives it away.
        typical = (rows['value'] / rows['shares']).median()
        rows['value'] *= 0.001 if typical > 1000 else 1000 if typical < 0.3 else 1
        rows['price'] = (rows['value'] / rows['shares']).where(rows['value'] >= MIN_VALUE)
        same_quarter = before is not None and (report - before_report).days < 100
        changes = rows[['shares', 'price']] / before.reindex(rows.index) if same_quarter else np.nan
        rows[['change', 'price_change']] = changes
        # The unit can also change from one filing to the next.
        unit = rows['price_change'].median()
        rows['price_change'] *= 0.001 if unit > 100 else 1000 if unit < 0.01 else 1
        rows['day'] = (report - pd.Timestamp(0)).days
        found.append(rows.loc[rows['price'].notna(), ['day', 'price', 'change', 'price_change']])
        before, before_report = rows[['shares', 'price']], report
    if not found:
        return None
    rows = pd.concat(found).reset_index()
    return rows.astype({'cusip': 'category', 'day': 'i4', 'price': 'f4', 'change': 'f4', 'price_change': 'f4'})


def _most_likely_splits(share_changes, group, price_changes):
    '''2 for every security and quarter in which each share became two, 1 if there was no split.

    share_changes: of every fund, group: the security and quarter they belong to,
    price_changes: of every security and quarter. Changes are logarithms.
    '''
    def shares(change):
        # One fund in seven keeps exactly the same number of shares. This distribution describes the others.
        return np.log(14.5 * (np.abs(change) < 0.005) + 0.0327 / (0.0144 + change * change))

    def price(change):
        return -2 * np.log1p((change / 0.35) ** 2)
    funds = np.maximum(np.bincount(group, minlength=len(price_changes)), 1)
    without = shares(share_changes), price(price_changes)
    splits, best = np.ones(len(price_changes)), np.zeros(len(price_changes))
    for split in SPLITS:
        change = np.float32(np.log(split))
        evidence = np.bincount(group, shares(share_changes - change) - without[0], len(price_changes))
        # Funds often do the same, so 100 of them say only 10 times as much as one. And splits are rare.
        likelihood = evidence / np.sqrt(funds) + price(price_changes + change) - without[1] - 8
        better = likelihood > best
        splits[better], best[better] = split, likelihood[better]
    return splits


def _after_the_end(funds, change):
    '''Which quarters come after the last one in which a CUSIP was valid?

    After a takeover or a reverse split the security has another CUSIP. A few funds still report the old one,
    at the price of the new security.

    funds: how many of them report a CUSIP in a quarter, change: log of the change in its price since the last one.
    '''
    def by_cusip(series):
        return series.groupby(level='cusip', observed=True)
    day = pd.Series(funds.index.get_level_values('day'), funds.index)
    following = by_cusip(funds).shift(-1).where(by_cusip(day).shift(-1) - day < 100, 0)
    most_later = by_cusip(by_cusip(funds[::-1]).cummax()[::-1]).shift(-1)
    hardly_any = (funds >= 5) & (following < funds / 5) & (most_later < funds / 5)
    # A few funds in the next quarter can also show what became of it: a takeover at a good price, or a bankruptcy.
    end = hardly_any & ((following == 0) | (by_cusip(change).shift(-1) > np.log(2)))
    return by_cusip(end.astype(int)).cumsum() - end > 0


def quarter_end_prices(since='1998-12-31'):
    '''Split-adjusted price per CUSIP and quarter end: a Series with both in its index.'''
    folders = sorted(glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, '*')))
    since = pd.Timestamp(since).tz_localize(None)
    with concurrent.futures.ProcessPoolExecutor() as pool:
        funds = [rows for rows in pool.map(_fund_prices, [(folder, since) for folder in folders], chunksize=4)
                 if rows is not None]
    # 30 million positions have to fit into the memory of a small computer: numbers instead of texts.
    cusips = pd.api.types.union_categoricals([rows.pop('cusip') for rows in funds])
    names, same = np.unique([normalize_cusip(c) for c in cusips.categories], return_inverse=True)
    rows = pd.concat(funds, ignore_index=True)
    funds.clear()
    rows['cusip'] = pd.Categorical.from_codes(same[cusips.codes], names)
    by_quarter = rows.groupby(['cusip', 'day'], observed=True)
    prices, funds, group = by_quarter['price'].median().astype(float), by_quarter.size(), by_quarter.ngroup()
    # Some funds file the shares of a company under the code of its warrants. Comparing each fund with its own filing
    # before keeps the two apart.
    change = np.log(by_quarter['price_change'].median().astype(float)).fillna(
        np.log(prices / prices.groupby(level='cusip', observed=True).shift()))
    held = rows['change'].gt(0).to_numpy()
    splits = _most_likely_splits(np.log(rows['change'].to_numpy()[held]), group.to_numpy()[held],
                                 change.fillna(0).to_numpy())
    few = by_quarter['price_change'].count() < ENOUGH_FUNDS
    del rows, by_quarter, group, held
    change += np.log(splits)

    valid = ~_after_the_end(funds, change)
    prices, change, few = prices[valid], change[valid], few[valid]

    def by_cusip(series):
        return series.groupby(level='cusip', observed=True)
    following = by_cusip(change).shift(-1)
    spike = (few & by_cusip(few).shift(-1, fill_value=False) & (change * following < 0)
             & (np.minimum(change.abs(), following.abs()) > np.log(4)))
    after_spike = by_cusip(spike).shift(fill_value=False)
    change = change.mask(spike, (change + following) / 2).mask(after_spike, (by_cusip(change).shift() + change) / 2)
    change = change.mask(few & ~change.between(LARGEST_FALL, LARGEST_RISE), 0).fillna(0)
    adjusted = by_cusip(prices).transform('first') * np.exp(by_cusip(change).cumsum())
    days = pd.to_datetime(adjusted.index.levels[1], unit='D', utc=True)
    return adjusted.set_axis(adjusted.index.set_levels(days, level='day').set_names(['cusip', 'report']))


def unusable_tickers(quarterly, closes, tickers):
    '''CUSIPs for which Yahoo has the wrong prices under their ticker.

    When a company disappears its ticker is free again, and Yahoo only knows the next owner. The price
    of that one does not move like the price in the filings. And the history of a few securities
    contains dividends that were never paid.
    '''
    own = quarterly.rename('filed').reset_index().astype({'cusip': str})
    own['ticker'] = own['cusip'].map(tickers)
    own = own[own['ticker'].isin(closes.columns)]
    days = closes.index.searchsorted(own['report'], side='right') - 1
    own['yahoo'] = closes.to_numpy()[np.maximum(days, 0), closes.columns.get_indexer(own['ticker'])]
    own.loc[days < 0, 'yahoo'] = np.nan
    change = np.log(own[['filed', 'yahoo']]).groupby(own['cusip']).diff()
    a_quarter = own['report'].groupby(own['cusip']).diff() < pd.Timedelta(days=100)
    change = change[a_quarter].dropna().assign(cusip=own['cusip'])
    change['difference'] = change['filed'] - change['yahoo']

    by_cusip = change.groupby('cusip')
    quarters, typical = by_cusip.size(), by_cusip['difference'].median()
    spread = (change['difference'] - change['cusip'].map(typical)).abs().groupby(change['cusip']).median()
    together = by_cusip[['filed', 'yahoo']].corr()['yahoo'].xs('filed', level=1)
    last = own.groupby('cusip')['report'].max().reindex(quarters.index)
    gone = last < own['report'].max() - pd.Timedelta(days=300)
    # Yahoo's prices include the dividends, so they cannot rise less than the ones in the filings. They can rise
    # 5% more per quarter, because a few funds pay that much, but not for five years.
    another_company = (spread > 0.05) & ~(together > 0.7) | (typical > 0.05)
    wrong = another_company & gone & (quarters >= 3) | (another_company | (typical < -0.05)) & (quarters >= 20)
    return list(wrong.index[wrong])


def daily_prices(quarterly, market):
    '''Daily prices for one security from its quarter-end prices.

    In between it is assumed to move with the market, plus or minus whatever it takes to arrive at
    the next known price. After the last one it stays flat, before the first one it is unknown.
    '''
    days, ends = (index.tz_convert(None).to_numpy().astype('datetime64[D]').astype('int64')
                  for index in (market.index, quarterly.index))
    at_end = market.to_numpy()[np.maximum(days.searchsorted(ends, side='right') - 1, 0)]
    relative = np.interp(days, ends, np.log(quarterly.to_numpy() / at_end))
    path = market.to_numpy() * np.exp(relative)
    path[days > ends[-1]] = quarterly.iloc[-1]
    path[days < ends[0]] = np.nan
    return pd.Series(path, index=market.index)

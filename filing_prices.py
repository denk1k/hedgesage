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

from fetch_hedge_fund_allocations import PAST_ALLOCATIONS_DIR, normalize_cusip

# Values used to be filed in thousands of dollars, so the price of a smaller position is too rough.
MIN_VALUE = 50_000
SPLITS = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100])
SPLITS = np.concatenate([[1], SPLITS, 1 / SPLITS])
# Quarterly changes beyond these are mistakes in the filings and are ignored.
LARGEST_RISE, LARGEST_FALL = np.log(5), np.log(1 / 200)


def _fund_prices(job):
    '''Price and change in the number of shares of every stock in every filing of one fund.'''
    folder, since = job
    found, before, before_report = [], None, None
    for path in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        report = pd.Timestamp(os.path.basename(path)[:-4], tz='UTC')
        if report < since or not report.is_quarter_end:
            continue
        rows = pd.read_csv(path, usecols=['cusip', 'value', 'shares'], dtype={'cusip': str})
        rows = rows[rows['cusip'].str[6:8].str.isdigit()]  # numbers with letters there belong to bonds
        rows = rows.groupby('cusip').sum()
        rows = rows[(rows['value'] > 0) & (rows['shares'] > 0)]
        # Values of filings made in 2023 to 2025 were stored 1,000 times too high, and some filers use the
        # wrong unit. Half of a fund's stocks costing more than $1,000 or less than 30 cents gives it away.
        typical = (rows['value'] / rows['shares']).median()
        rows['value'] *= 0.001 if typical > 1000 else 1000 if typical < 0.3 else 1
        rows['price'] = rows['value'] / rows['shares']
        same_quarter = before is not None and (report - before_report).days < 100
        rows['change'] = rows['shares'] / before.reindex(rows.index) if same_quarter else np.nan
        found.append(rows.loc[rows['value'] >= MIN_VALUE, ['price', 'change']].assign(report=report).reset_index())
        before, before_report = rows['shares'], report
    return pd.concat(found) if found else None


def quarter_end_prices(since='2000-01-01'):
    '''Split-adjusted price per CUSIP and quarter end: a Series with both in its index.'''
    folders = sorted(glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, '*')))
    jobs = [(folder, pd.to_datetime(since, utc=True)) for folder in folders]
    with concurrent.futures.ProcessPoolExecutor() as pool:
        rows = pd.concat([part for part in pool.map(_fund_prices, jobs, chunksize=4) if part is not None])
    rows['cusip'] = rows['cusip'].map({c: normalize_cusip(c) for c in rows['cusip'].unique()}).astype('category')
    keys = ['cusip', 'report']
    prices = rows.groupby(keys, observed=True)['price'].median()

    # Most funds keep most positions unchanged. If the most common change in the number of shares is
    # a doubling and the price has roughly halved, there was a 2-for-1 split.
    nearest = np.abs(np.log(rows['change'].to_numpy()[:, None] / SPLITS)).argmin(axis=1)
    rows['split'] = SPLITS[nearest]
    unchanged = rows[(rows['change'] / rows['split'] - 1).abs() < 0.005]
    votes = unchanged.groupby([*keys, 'split'], observed=True).size().sort_values()
    splits = votes.reset_index('split')['split'].groupby(level=keys, observed=True).last().reindex(prices.index).fillna(1)

    def by_cusip(series):
        return series.groupby(level='cusip', observed=True)
    change = np.log(prices / by_cusip(prices).shift())
    adjusted = change + np.log(splits)
    change = adjusted.where(adjusted.abs() < change.abs(), change)
    # A mistake in one filing can also distort a rarely held security for a single quarter only.
    following = by_cusip(change).shift(-1)
    spike = (change * following < 0) & (np.minimum(change.abs(), following.abs()) > np.log(2.5))
    after_spike = by_cusip(spike).shift(fill_value=False)
    change = change.mask(spike, (change + following) / 2).mask(after_spike, (by_cusip(change).shift() + change) / 2)
    change = change.where(change.between(LARGEST_FALL, LARGEST_RISE), 0)
    return by_cusip(prices).transform('first') * np.exp(by_cusip(change).cumsum())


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

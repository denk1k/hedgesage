'''
Simulates copying a fund's 13F portfolio.

  copy         buys the reported weights on the day each filing became public
  copy_scaled  the same, scaled so the holdings that can be priced add up to 100%
  fund         buys on the report date (quarter end), before the public could know
'''
import glob
import os
from typing import NamedTuple

import numpy as np
import pandas as pd

from data_downloader import CALENDAR_TICKER, is_priceable, price_path
from fetch_hedge_fund_allocations import PAST_ALLOCATIONS_DIR, clean_ticker, load_cusip_ct, normalize_cusip
from filing_prices import daily_prices

BACKTESTS_DIR = './sec/backtests'
STRATEGIES = ('copy', 'copy_scaled', 'fund')
INITIAL_INVESTMENT = 1_000_000

# 13Fs are quarterly and due within 45 days. A fund that has been silent for longer than
# this has nothing left to copy, so its simulated portfolio is closed. If a fund reports that it
# holds nothing, that happens at once.
MAX_FILING_AGE = pd.Timedelta(days=200)
# After a longer hole between two reports with holdings, the backtest starts over. Some funds did not file for
# years, and a few filings from before mid-2013 cannot be read, so nobody knows what the fund held in between.
MAX_HOLE = pd.Timedelta(days=400)
# The smallest holdings that together make up the last 1% of a portfolio are left in cash.
# That avoids downloading thousands of prices that cannot move the result.
WEIGHT_COVERAGE = 0.99
# A price that rises more than 20-fold in a day is a data error (unadjusted reverse split, reused
# ticker). Everything before the last such jump is treated as unknown.
EXTREME_DAILY_RETURN = 20.0


def compute_stats(series):
    series = series.dropna()
    if len(series) < 2 or series.iloc[0] <= 0:
        return None
    daily = series.pct_change(fill_method=None).replace([np.inf, -np.inf], np.nan).fillna(0)
    std = daily.std()
    max_drawdown = (series / series.cummax() - 1).min()
    years = (series.index[-1] - series.index[0]).days / 365.25
    total_return = series.iloc[-1] / series.iloc[0] - 1
    annualized = (1 + total_return) ** (1 / years) - 1 if years > 0 else total_return
    return {
        'start_date': series.index[0].strftime('%Y-%m-%d'),
        'end_date': series.index[-1].strftime('%Y-%m-%d'),
        'final_portfolio_value': float(series.iloc[-1]),
        'total_return': float(total_return),
        'annualized_return': float(annualized),
        'sharpe_ratio': float(daily.mean() / std * np.sqrt(252)) if std > 0 else 0.0,
        'max_drawdown': float(max_drawdown),
        # None rather than infinity, which is not valid JSON and would break the site.
        'calmar_ratio': float(annualized / abs(max_drawdown)) if max_drawdown < 0 else None,
    }


def scenario(alloc_df, prices_df, initial_investment, name, specific_start_date=None, scaled=False):
    '''Value of a portfolio that moves to the weights in alloc_df on each of its dates.

    Each switch happens at that day's close, after the old holdings have earned that day's
    return. Weights that do not add up to 1 leave the rest in cash, and so do holdings without a
    price that day, unless scaled is set: then their weight is spread over the others.
    '''
    if alloc_df.empty or prices_df.empty:
        return None, {}
    start = (pd.to_datetime(specific_start_date) if specific_start_date is not None
             else max(prices_df.index.min(), alloc_df.index.min()))
    prices_df = prices_df.loc[start:]
    tickers = prices_df.columns.intersection(alloc_df.columns)
    if prices_df.empty or len(tickers) == 0:
        return None, {}

    alloc_df = alloc_df.sort_index().fillna(0)
    invested = alloc_df.sum(axis=1).to_numpy(float)
    weights = alloc_df[tickers].to_numpy(float)
    column = prices_df.columns.get_indexer(tickers)
    prices = prices_df.to_numpy()

    # Which row of alloc_df is in force each day; -1 before the first one.
    in_force = alloc_df.index.searchsorted(prices_df.index, side='right') - 1
    switch_days = [0] + [i for i in range(1, len(in_force)) if in_force[i] != in_force[i - 1]]

    values = np.empty(len(prices_df))
    value = float(initial_investment)
    for n, day in enumerate(switch_days):
        end = switch_days[n + 1] if n + 1 < len(switch_days) else len(prices_df) - 1
        target = weights[in_force[day]] if in_force[day] >= 0 else np.zeros(len(tickers))
        today = prices[day, column].astype(float)
        held = (target > 0) & (today > 0)
        if scaled and held.any():
            target = target / target[held].sum() * invested[in_force[day]]
        shares = value * target[held] / today[held]
        cash = value - (shares * today[held]).sum()
        path = prices[day:end + 1][:, column[held]].astype(float) @ shares + cash
        worthless = np.flatnonzero(~(path > 0))
        if worthless.size:  # keep the last known value until the next switch
            path[worthless[0]:] = path[worthless[0] - 1] if worthless[0] else value
        values[day:end + 1] = path
        value = path[-1]

    series = pd.Series(values, index=prices_df.index, name=f'PortfolioValue_{name}')
    return series, compute_stats(series) or {}


class Prices(NamedTuple):
    daily: pd.DataFrame     # cleaned closes, one column per ticker
    last_traded: pd.Series  # the last day on which Yahoo has a price for each ticker
    market: pd.Series       # the S&P 500, which is also the trading calendar


def _read_report(path, table):
    '''[(filing date, the largest holdings known by then (index: CUSIP, columns: ticker, weight))]. That is more than
    one if the fund added holdings later.'''
    df = pd.read_csv(path, usecols=['ticker', 'cusip', 'allocation_percent', 'filingDate'],
                     dtype={'ticker': str, 'cusip': str, 'filingDate': str}, keep_default_na=False)
    df['cusip'] = [normalize_cusip(c) for c in df['cusip']]
    # The conversion table improves over time, so it wins over the ticker saved with the filing.
    df['ticker'] = [table.get(c) or clean_ticker(saved) for c, saved in zip(df['cusip'], df['ticker'])]
    df['weight'] = pd.to_numeric(df['allocation_percent'], errors='coerce') / 100
    versions, last = [], df['filingDate'].max()
    for filed in sorted(df['filingDate'].unique()):
        known = df[df['filingDate'] <= filed]
        if filed < last:
            known = known.assign(weight=known['weight'] / known['weight'].sum())
        # A security can be listed on several rows, one per co-manager: they add up.
        holdings = known[known['weight'] > 0].groupby('cusip').agg({'ticker': 'first', 'weight': 'sum'})
        holdings = holdings.sort_values('weight', ascending=False)
        before = holdings['weight'].cumsum() - holdings['weight']
        versions.append((filed, holdings[before < WEIGHT_COVERAGE * holdings['weight'].sum()]))
    return versions


def read_filings(cik, since=None, table=None):
    '''[(filing date, report date, holdings)] of a fund since its last long hole, oldest report first.

    A report to which the fund added holdings later comes once for each date, always with everything known by then.
    Reports that the fund holds nothing count between two others, and the first of them after the last one.
    since: only load what is needed to simulate from that date on.
    '''
    paths = sorted(glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, cik.zfill(10), '*.csv')))
    if since is not None:
        # The report in force on that date can be up to a quarter plus its filing delay old.
        oldest = (pd.Timestamp(since) - MAX_FILING_AGE - pd.Timedelta(days=50)).strftime('%Y-%m-%d')
        paths = [p for p in paths if os.path.basename(p)[:-4] >= oldest]
    table = load_cusip_ct() if table is None else table
    filings = [(filed, os.path.basename(path)[:-4], holdings) for path in paths
               for filed, holdings in _read_report(path, table)]
    if since is not None:
        in_force = [report for filed, report, _ in filings if filed <= f'{since:%Y-%m-%d}']
        filings = [f for f in filings if not in_force or f[1] >= in_force[-1]]
    invested = [i for i, (_, _, holdings) in enumerate(filings) if len(holdings)]
    if not invested:
        return []
    holes = np.flatnonzero(np.diff(pd.to_datetime([filings[i][1] for i in invested])) > MAX_HOLE)
    return filings[invested[holes[-1] + 1 if len(holes) else 0]:invested[-1] + 2]


def tickers_in(filings):
    '''Every ticker in the filings that Yahoo can be asked about.'''
    return {t for _, _, holdings in filings for t in holdings['ticker'].unique() if is_priceable(t)}


def _allocation_table(portfolios):
    table = pd.DataFrame.from_dict({pd.Timestamp(d, tz='UTC'): w for d, w in portfolios.items()}, orient='index')
    # from_dict leaves out the days on which the fund holds nothing.
    table = table.reindex(pd.DatetimeIndex(sorted(portfolios), tz='UTC')).fillna(0.0)
    # Move to cash if the next filing took too long to arrive.
    silent = [d + MAX_FILING_AGE for d, following in zip(table.index, table.index[1:])
              if following - d > MAX_FILING_AGE]
    if silent:
        table = pd.concat([table, pd.DataFrame(0.0, index=silent, columns=table.columns)]).sort_index()
    table.index.name = 'date'
    return table


def allocate(filings, prices):
    '''Target weights per date for each strategy.

    A holding goes by its ticker if Yahoo has a price for it at the time of the report, and by its
    CUSIP if not, which add_filing_prices then finds a price for.
    '''
    weights = {}
    for filed, report, holdings in filings:
        day = max(pd.Timestamp(report, tz='UTC'), prices.daily.index[0])
        priced = prices.daily.loc[:day].iloc[-1].notna() & (prices.last_traded > day - pd.Timedelta(days=10))
        known = holdings['ticker'].isin(priced.index[priced])
        weights[filed, report] = holdings['weight'].groupby(holdings['ticker'].where(known, holdings.index)).sum()
    by_report = {report: table for (_, report), table in weights.items()}  # the last version of each

    # On each filing date, switch to the newest report known by then. Funds sometimes file many
    # overdue quarters on one day, or an old quarter after a newer one.
    copy, newest_report = {}, ''
    for filed, report in sorted(weights):
        if report >= newest_report:
            newest_report = report
            copy[filed] = weights[filed, report]
    copy = _allocation_table(copy)
    total = copy.sum(axis=1)
    scaled = copy.div(total.where(total > 0), axis=0).fillna(0.0)
    return dict(zip(STRATEGIES, (copy, scaled, _allocation_table(by_report))))


def add_filing_prices(prices, allocations, quarterly):
    '''Daily prices of everything in the allocations: from Yahoo, or else from the filings themselves
    (see filing_prices.py).'''
    held = pd.Index(sorted(set().union(*(table.columns for table in allocations.values()))))
    known = held.intersection(prices.daily.columns)
    found = quarterly[quarterly.index.isin(held.difference(known), level='cusip')]
    columns = {cusip: daily_prices(series.droplevel('cusip'), prices.market)
               for cusip, series in found.groupby(level='cusip', observed=True)}
    return pd.concat([prices.daily[known], pd.DataFrame(columns, index=prices.daily.index)], axis=1)


def clean_prices(closes):
    '''Put closes on the exchange calendar, remove impossible ones and fill the gaps between them.'''
    # Today's price keeps changing until the exchange closes.
    market = closes[CALENDAR_TICKER].dropna()
    market = market[market.index < pd.Timestamp.now(tz='UTC').normalize()]
    daily = closes.drop(columns=CALENDAR_TICKER).reindex(market.index)
    daily = daily.where(daily > 0)
    last_traded = pd.Series({t: daily[t].last_valid_index() for t in daily}, dtype=market.index.dtype)
    daily = daily.ffill()
    jumps = daily.pct_change(fill_method=None) > EXTREME_DAILY_RETURN
    before_last_jump = jumps[::-1].cummax()[::-1].shift(-1, fill_value=False)
    # Days before the first known price stay empty. Yahoo keeps only the last price of a company
    # that was delisted, and stretching that one over the years would look like a flat stock.
    return Prices(daily.mask(before_last_jump), last_traded, market)


def load_prices(tickers):
    '''Adjusted closes from ./data/historical, cleaned. None without the S&P 500.'''
    columns = {}
    for ticker in dict.fromkeys([CALENDAR_TICKER, *tickers]):
        if os.path.exists(price_path(ticker)):
            # Half the usual precision is still seven digits, and this can be 100 million prices.
            closes = pd.read_csv(price_path(ticker), index_col='date', parse_dates=['date'], dtype={'close': 'f4'})
            if len(closes):
                closes = closes['close'].tz_localize('UTC')
                columns[ticker] = closes.reindex(columns[CALENDAR_TICKER].index) if columns else closes
        if not columns:
            return None
    return clean_prices(pd.DataFrame(columns))


def closing_date(last_filing, holds_something=True):
    '''The day a portfolio is closed if no new filing follows this one.'''
    return pd.to_datetime(last_filing, utc=True) + (MAX_FILING_AGE if holds_something else pd.Timedelta(0))


def series_path(cik):
    return os.path.join(BACKTESTS_DIR, f'{cik.zfill(10)}_backtest_values.csv')


def read_series(cik):
    if not os.path.exists(series_path(cik)):
        return None
    df = pd.read_csv(series_path(cik), index_col='date')
    df.index = pd.to_datetime(df.index, utc=True).normalize()
    df = df[~df.index.duplicated(keep='last')].sort_index()
    return df if len(df) else None


def write_series(cik, columns):
    '''Plain dates and whole cents keep the files small, and unchanged history byte-identical.'''
    os.makedirs(BACKTESTS_DIR, exist_ok=True)
    df = pd.DataFrame({f'PortfolioValue_{s}': columns[s] for s in STRATEGIES if s in columns})
    df.to_csv(series_path(cik), index_label='date', date_format='%Y-%m-%d', float_format='%.2f')


def summarize(columns):
    '''Statistics of each strategy in the flat layout used by top_funds.json.'''
    results = {}
    for strategy, series in columns.items():
        for key, value in (compute_stats(series) or {}).items():
            results[f'{key}_{strategy}'] = round(value, 6) if isinstance(value, float) else value
    return results


def backtest_hedge_fund(cik, quarterly, prices=None, table=None, initial_investment=INITIAL_INVESTMENT):
    '''Backtest a fund over its whole filing history and save the daily values.

    quarterly: prices from filing_prices.quarter_end_prices().
    prices: from load_prices(), if they are loaded already.
    Returns the statistics for top_funds.json, or None if there is nothing to simulate.
    '''
    filings = read_filings(cik, table=table)
    prices = prices or load_prices(tickers_in(filings))
    if not filings or prices is None:
        return None
    allocations = allocate(filings, prices)
    daily = add_filing_prices(prices, allocations, quarterly)
    columns = {}
    for strategy, weights in allocations.items():
        closing = closing_date(weights.index[-1], weights.iloc[-1].any())
        series, _ = scenario(weights, daily.loc[:closing], initial_investment, strategy,
                             scaled=strategy == 'copy_scaled')
        if series is not None and len(series) > 1:
            columns[strategy] = series
    if not columns:
        return None
    write_series(cik, columns)
    return summarize(columns)

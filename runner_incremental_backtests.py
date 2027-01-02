'''
Brings every backtest up to date. Runs weekly on GitHub (.github/workflows/weekly_backtests.yml).

Needs no stored price history. It downloads the last months of prices for what the funds hold,
replays each strategy from a day on which it rebalanced, because only then the portfolio is
known exactly, and continues the stored series from there. Stored values are only replaced
where the replay disagrees with them, for example when a filing has arrived for a quarter
that was already simulated.
'''
import sys

import pandas as pd

from backtester import (add_filing_prices, allocate, backtest_hedge_fund, clean_prices, closing_date,
                        read_filings, read_series, scenario, summarize, tickers_in, write_series)
from data_downloader import CALENDAR_TICKER, download_price_history, fetch_closes, is_priceable
from fetch_hedge_fund_allocations import load_cusip_ct, load_top_funds, refresh_tickers, save_top_funds
from filing_prices import quarter_end_prices
from runner_do_point_in_time_backtests import main as build_walk_forward

# How far before the end of a stored series the replay starts. Filings are quarterly, so this
# always contains a rebalance.
REPLAY = pd.Timedelta(days=200)
# Prices start a quarter earlier, so that they include the quarter end before the replay.
QUARTER = pd.Timedelta(days=100)
# Replayed and stored values differ by rounding only, unless the data behind them changed.
TOLERANCE = 1e-4
# A finished series ends on the last trading day before its closing date, at most this much earlier.
LONG_WEEKEND = pd.Timedelta(days=4)
# If Yahoo has current prices for less than this share of the stocks held, it is having problems.
MIN_PRICED = 0.7


def extend_series(stored, weights, prices, scaled=False):
    '''Continue a stored daily series to the end of prices. None if there is no day to start from.'''
    stored = stored.dropna()
    if stored.empty:
        return None  # when the series was written, the first filing was not out yet
    closing = closing_date(weights.index[-1], weights.iloc[-1].any())
    if closing <= stored.index[-1] + LONG_WEEKEND:
        return stored  # the fund stopped filing, and this strategy ends before the others
    rebalances = weights.index[(weights.index >= prices.index[0]) & (weights.index <= stored.index[-1])]
    if len(rebalances) == 0:
        return None
    start = prices.index[min(prices.index.searchsorted(rebalances[0]), len(prices) - 1)]
    if start not in stored.index:
        return None
    prices = prices.loc[:closing]
    replay, _ = scenario(weights, prices, stored[start], 'replay', start, scaled)
    if replay is None:
        return None
    overlap = replay.index.intersection(stored.index)
    differs = overlap[(replay[overlap] / stored[overlap] - 1).abs() > TOLERANCE]
    kept = stored[stored.index < differs[0]] if len(differs) else stored
    joint = overlap[overlap <= kept.index[-1]][-1]
    return pd.concat([kept, replay[replay.index > kept.index[-1]] * kept.iloc[-1] / replay[joint]])


def run_incremental_backtests():
    top_funds, table = load_top_funds(), load_cusip_ct()

    queue, rebuild = {}, []
    for cik in top_funds:
        stored = read_series(cik)
        since = stored.index[-1] - REPLAY if stored is not None else None
        filings = read_filings(cik, since=since, table=table)
        if not filings:
            continue
        if stored is None:
            rebuild.append(cik)
        # A fund that stopped filing has a finished series. Its newest report decides, not a later change to an older one.
        elif closing_date(filings[-1][0], len(filings[-1][2])) > stored.index[-1] + LONG_WEEKEND:
            queue[cik] = stored, filings, since

    if queue:
        first_day = min(since for _, _, since in queue.values()) - QUARTER
        tickers = set().union(*(tickers_in(filings) for _, filings, _ in queue.values()))
        print(f'{len(queue)} funds to extend, {len(tickers)} tickers from {first_day.date()} on')
        closes = fetch_closes([CALENDAR_TICKER, *sorted(tickers)], first_day.strftime('%Y-%m-%d'))
        if CALENDAR_TICKER not in closes:
            sys.exit('Yahoo returned no data for the S&P 500, stopping before anything is written.')
        closes.index = closes.index.tz_localize('UTC')
        prices = clean_prices(closes)
        held = pd.concat([filings[-1][2] for _, filings, _ in queue.values()])
        held = held[held['ticker'].map(is_priceable)]  # leaves out bonds
        traded = prices.last_traded.index[prices.last_traded > prices.daily.index[-1] - pd.Timedelta(days=10)]
        gone = held[~held['ticker'].isin(traded)]
        share = 1 - gone['weight'].sum() / held['weight'].sum() if len(held) else 1
        print(f'Yahoo has a current price for {share:.1%} of the stocks held')
        if share < MIN_PRICED:
            sys.exit(f'That is less than {MIN_PRICED:.0%}, stopping before anything is written.')
        allocations = {cik: allocate(filings, prices) for cik, (_, filings, _) in queue.items()}
        quarterly = quarter_end_prices(since=first_day)

    results = {}
    for cik, (stored, _, since) in queue.items():
        daily = add_filing_prices(prices, allocations[cik], quarterly)
        columns = {}
        for strategy, weights in allocations[cik].items():
            window = daily.loc[since:, daily.columns.intersection(weights.columns)]
            columns[strategy] = extend_series(stored[f'PortfolioValue_{strategy}'], weights, window,
                                              scaled=strategy == 'copy_scaled')
        if any(series is None for series in columns.values()):
            rebuild.append(cik)
            continue
        write_series(cik, columns)
        results[cik] = summarize(columns)

    if rebuild:
        print(f'{len(rebuild)} funds need their whole history: {", ".join(rebuild)}')
        download_price_history(sorted(set().union(
            *(tickers_in(read_filings(cik, table=table)) for cik in rebuild))))
        quarterly = quarter_end_prices()
        for cik in rebuild:
            results[cik] = backtest_hedge_fund(cik, quarterly, table=table)

    for cik, result in results.items():
        if result:
            top_funds[cik]['backtest_results'] = result
    save_top_funds(top_funds)
    print(f'{len(results)} backtests updated')

    if queue:
        # Yahoo moves the prices of a company that changes its ticker to the new one. The next run
        # uses what this finds; until then, the prices come from the filings.
        refresh_tickers(gone.index[gone['weight'] > 0.005].unique())


if __name__ == '__main__':
    run_incremental_backtests()
    build_walk_forward()

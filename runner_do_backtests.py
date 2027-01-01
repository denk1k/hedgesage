'''
Recomputes every backtest from scratch: prices since 1999 for everything the funds ever held,
then all funds, then the walk-forward portfolio. Takes one to two hours, mostly waiting for
Yahoo, and can be started again if it is interrupted.

The weekly job on GitHub (runner_incremental_backtests.py) keeps the results current. This
script is for changes that reach into the past, such as a corrected ticker mapping or a change
in backtester.py.
'''
import argparse
import concurrent.futures
import json
import os

from backtester import (BACKTESTS_DIR, backtest_hedge_fund, load_prices, read_filings, read_series,
                        tickers_in)
from data_downloader import download_price_history
from fetch_hedge_fund_allocations import (TOP_FUNDS_PATH, fetch_all_past_allocations, load_cusip_ct,
                                          save_cusip_ct, stored_reports)
from filing_prices import quarter_end_prices, unusable_tickers
from runner_do_point_in_time_backtests import main as build_walk_forward

_table = _quarterly = _prices = None  # the same for every fund


def _start_worker(*shared):
    global _table, _quarterly, _prices
    _table, _quarterly, _prices = shared


def _tickers(cik):
    return tickers_in(read_filings(cik, table=_table))


def _backtest(cik):
    return backtest_hedge_fund(cik, _quarterly, _prices, _table)


def _in_parallel(work, ciks, label, *shared):
    '''Results of work(cik) by CIK, with about 20 progress lines.'''
    with concurrent.futures.ProcessPoolExecutor(initializer=_start_worker, initargs=shared) as pool:
        results = {}
        for n, (cik, result) in enumerate(zip(ciks, pool.map(work, ciks)), 1):
            results[cik] = result
            if n % max(1, len(ciks) // 20) == 0 or n == len(ciks):
                print(f'  {label}: {n}/{len(ciks)} funds', flush=True)
    return results


def write_charts(ciks):
    '''A standalone chart per fund. The website draws its own from the CSV files.'''
    import plotly.graph_objects as go
    for cik in ciks:
        series = read_series(cik)
        fig = go.Figure([go.Scatter(x=series.index, y=series[c], mode='lines', name=c) for c in series])
        fig.update_layout(title=f'Hedge Fund Backtest Comparison: CIK {cik}', xaxis_title='Date',
                          yaxis_title='Portfolio Value (USD)', template='plotly_white')
        fig.write_html(os.path.join(BACKTESTS_DIR, f'{cik}_backtest.html'), include_plotlyjs='cdn')


def run_all_backtests(charts=False):
    with open(TOP_FUNDS_PATH) as f:
        ciks = list(json.load(f))
    # One after the other, because the SEC limits requests per address.
    for cik in ciks:
        if not stored_reports(cik):
            fetch_all_past_allocations(cik)

    print(f'Step 1/3: prices for everything {len(ciks)} funds ever held')
    table = load_cusip_ct()
    tickers = sorted(set().union(*_in_parallel(_tickers, ciks, 'holdings read', table, None, None).values()))
    download_price_history(tickers)

    print('Step 2/3: backtests')
    quarterly, prices = quarter_end_prices(), load_prices(tickers)
    wrong = unusable_tickers(quarterly, prices.daily, table)
    if wrong:
        print(f'  {len(wrong)} CUSIPs have a ticker for which Yahoo has the wrong prices')
        table.update(dict.fromkeys(wrong, 'N/A'))
        save_cusip_ct(table)
    results = _in_parallel(_backtest, ciks, 'backtested', table, quarterly, prices)
    results = {cik: result for cik, result in results.items() if result}
    with open(TOP_FUNDS_PATH) as f:
        top_funds = json.load(f)
    for cik, result in results.items():
        top_funds[cik]['backtest_results'] = result
    with open(TOP_FUNDS_PATH, 'w') as f:
        json.dump(top_funds, f, indent=4)
    if charts:
        write_charts(results)

    print('Step 3/3: walk-forward portfolio')
    build_walk_forward()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Download full price history and recompute every backtest.')
    parser.add_argument('--charts', action='store_true', help='also write a standalone HTML chart per fund')
    run_all_backtests(parser.parse_args().charts)

'''
Walk-forward test of the website's fund filter: what if you had picked funds with it all along?

Every quarter, once the 13F filings are in (about 45 days after quarter end), this screens all
funds with the website's filter (site_src/src/routes/+page.svelte) using only what was known on
that day. It invests in the TOP_N_FUNDS with the best Sharpe ratio, in proportion to that ratio,
and lets each fund's copied portfolio run until the next quarter. The simulation starts in the
first quarter in which MIN_QUALIFYING_FUNDS_AT_START funds pass the filter.

It builds on the "copy" series in ./sec/backtests and does not re-run any fund's backtest.

  sec/pit_etf_backtest_values.csv   daily value, next to the S&P 500 including dividends
  sec/pit_etf_meta.json             settings, results and the funds picked each quarter
'''
import json
import sys

import pandas as pd

from backtester import INITIAL_INVESTMENT, compute_stats, read_series
from data_downloader import BENCHMARK_TOTAL_RETURN, fetch_closes
from fetch_hedge_fund_allocations import TOP_FUNDS_PATH

# --- Config ---
# The filter has to stay equal to the defaults in +page.svelte.
MIN_SHARPE = 0.5
MIN_CALMAR = 0.3
MAX_DRAWDOWN = -0.40
MIN_TOTAL_RETURN = 1.5
MIN_ANNUALIZED_RETURN = 0.10
MIN_MONTHS = 120

MIN_QUALIFYING_FUNDS_AT_START = 10
TOP_N_FUNDS = 10

FILTER_METRIC = 'copy'
OUTPUT_VALUES_CSV = './sec/pit_etf_backtest_values.csv'
OUTPUT_META_JSON = './sec/pit_etf_meta.json'


def months_between(start, end):
    return (end.year - start.year) * 12 - start.month + end.month


def passes_filter(stats, months):
    if not stats or months < MIN_MONTHS:
        return False
    # Without any drawdown there is no Calmar ratio, and nothing to object to.
    calmar = stats['calmar_ratio'] if stats['calmar_ratio'] is not None else float('inf')
    return (stats['sharpe_ratio'] >= MIN_SHARPE and calmar >= MIN_CALMAR
            and stats['max_drawdown'] >= MAX_DRAWDOWN and stats['total_return'] >= MIN_TOTAL_RETURN
            and stats['annualized_return'] >= MIN_ANNUALIZED_RETURN)


def qualifying_funds(series, day):
    '''(cik, Sharpe ratio) of every fund that passes the filter on that day, best first.'''
    found = []
    for cik, values in series.items():
        # A series that ended earlier belongs to a fund that stopped filing: nothing left to copy.
        if values.index[-1] < day or months_between(values.index[0], day) < MIN_MONTHS:
            continue
        known = values[:day]
        stats = compute_stats(known)
        if passes_filter(stats, months_between(known.index[0], day)):
            found.append((cik, stats['sharpe_ratio']))
    return sorted(found, key=lambda fund: fund[1], reverse=True)


def rebalance_days(calendar):
    '''First trading day from the 15th of February, May, August and November on.'''
    days = [pd.Timestamp(year, month, 15, tz='UTC')
            for year in range(calendar[0].year, calendar[-1].year + 1) for month in (2, 5, 8, 11)]
    positions = [calendar.searchsorted(day) for day in days if calendar[0] <= day <= calendar[-1]]
    return list(dict.fromkeys(calendar[p] for p in positions))  # a gap in the data can map two dates to one day


def simulate(series, names):
    '''Daily value of the portfolio and one record per quarter, or (None, []) if it never starts.'''
    calendar = pd.DatetimeIndex(sorted(set().union(*(s.index for s in series.values()))))
    value, paths, records = float(INITIAL_INVESTMENT), [], []
    days = rebalance_days(calendar)
    for day, following in zip(days, days[1:] + [calendar[-1]]):
        qualified = qualifying_funds(series, day)
        if not records and len(qualified) < MIN_QUALIFYING_FUNDS_AT_START:
            continue
        picks = qualified[:TOP_N_FUNDS]
        total_sharpe = sum(sharpe for _, sharpe in picks)

        # Up to and including the next rebalance day: the old picks still earn that day's return.
        interval = calendar[(calendar >= day) & (calendar <= following)]
        path, selected = pd.Series(0.0 if picks else value, index=interval), []
        for cik, sharpe in picks:
            growth = series[cik].reindex(calendar, method='ffill')[interval]
            growth = growth / growth.iloc[0]
            invested = value * sharpe / total_sharpe
            path += invested * growth
            selected.append({
                'cik': cik, 'name': names[cik],
                'weight': round(sharpe / total_sharpe, 6), 'sharpe': round(sharpe, 4),
                'value_start': round(invested, 2), 'value_end': round(invested * growth.iloc[-1], 2),
                'fund_return': round(growth.iloc[-1] - 1, 6),
            })
        records.append({
            'date': day.strftime('%Y-%m-%d'), 'end_date': interval[-1].strftime('%Y-%m-%d'),
            'value_start': round(value, 2), 'value_end': round(path.iloc[-1], 2),
            'num_qualified': len(qualified), 'num_funds': len(picks), 'selected': selected,
        })
        paths.append(path)
        value = path.iloc[-1]
    if not records:
        return None, []
    values = pd.concat(paths)
    return values[~values.index.duplicated()], records  # a rebalance day is in two intervals, with one value


def main():
    with open(TOP_FUNDS_PATH, 'r') as f:
        top_funds = json.load(f)
    series = {}
    for cik in top_funds:
        stored = read_series(cik)
        if stored is not None:
            values = stored[f'PortfolioValue_{FILTER_METRIC}'].dropna()
            if len(values) > 1:
                series[cik] = values
    if not series:
        sys.exit('No backtests found. Run runner_do_backtests.py first.')

    values, records = simulate(series, {cik: info.get('name', cik) for cik, info in top_funds.items()})
    if values is None:
        sys.exit(f'There is no quarter in which {MIN_QUALIFYING_FUNDS_AT_START} funds pass the filter.')

    # The copied portfolios reinvest dividends, so the index they are compared with has to as well.
    benchmark = fetch_closes([BENCHMARK_TOTAL_RETURN], (values.index[0] - pd.Timedelta(days=10)).strftime('%Y-%m-%d'))
    if benchmark.empty:
        sys.exit('Yahoo returned no data for the S&P 500, keeping the previous result.')
    benchmark = benchmark[BENCHMARK_TOTAL_RETURN].tz_localize('UTC').reindex(values.index, method='ffill')
    benchmark *= INITIAL_INVESTMENT / benchmark.iloc[0]
    for record in records:
        record['benchmark_return'] = round(benchmark[record['end_date']] / benchmark[record['date']] - 1, 6)

    pd.DataFrame({'PortfolioValue_etf': values, 'SP500_total_return': benchmark}).to_csv(
        OUTPUT_VALUES_CSV, index_label='date', date_format='%Y-%m-%d', float_format='%.2f')
    meta = {
        'config': {
            'rebalance_schedule': 'quarterly_13f_filing_calendar',
            'min_qualifying_funds_at_start': MIN_QUALIFYING_FUNDS_AT_START, 'top_n_funds': TOP_N_FUNDS,
            'initial_investment': INITIAL_INVESTMENT, 'filter_metric': FILTER_METRIC,
            'filter': {'min_sharpe': MIN_SHARPE, 'min_calmar': MIN_CALMAR, 'max_drawdown': MAX_DRAWDOWN,
                       'min_total_return': MIN_TOTAL_RETURN, 'min_annualized_return': MIN_ANNUALIZED_RETURN,
                       'min_months': MIN_MONTHS},
        },
        'start_date': values.index[0].strftime('%Y-%m-%d'), 'end_date': values.index[-1].strftime('%Y-%m-%d'),
        'backtest_results': compute_stats(values), 'benchmark_results': compute_stats(benchmark),
        'num_rebalances': len(records), 'num_funds_screened': len(series), 'windows': records,
    }
    with open(OUTPUT_META_JSON, 'w') as f:
        json.dump(meta, f, indent=2)
    print(f"Walk-forward {meta['start_date']} to {meta['end_date']}: {meta['backtest_results']['total_return']:+.1%}, "
          f"S&P 500 with dividends {meta['benchmark_results']['total_return']:+.1%}")


if __name__ == '__main__':
    main()

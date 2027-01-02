'''
Yahoo Finance prices for the backtests.

Every price here is a close adjusted for splits and dividends. A download always covers
the whole window it is asked for and never extends an older file: Yahoo re-bases the
adjusted history on every split and dividend, so gluing new rows onto old ones creates a
fake jump at the seam (a 10-for-1 split would look like a 90% crash).
'''
import concurrent.futures
import logging
import os
import threading
import time

import numpy as np
import pandas as pd
import yfinance as yf
from yfinance.exceptions import YFRateLimitError

PRICE_DIR = './data/historical'
FULL_HISTORY_START = '1999-01-01'
# The S&P 500 price index doubles as the trading calendar.
CALENDAR_TICKER = '^GSPC'
BENCHMARK_TOTAL_RETURN = '^SP500TR'
BENCHMARK_PATH = './sec/sp500_total_return.csv'

# Yahoo blocks an address for several minutes after a burst of roughly a thousand
# requests, so downloads run at a steady pace instead of as fast as possible.
REQUESTS_PER_SECOND = float(os.environ.get('YAHOO_REQUESTS_PER_SECOND', 4))
THREADS = 6

logging.getLogger('yfinance').setLevel(logging.CRITICAL)


def is_priceable(ticker):
    '''False for unmapped CUSIPs and for bond/option descriptions such as "T 4.5 02/15/36".'''
    return (isinstance(ticker, str) and ticker not in ('', 'N/A', 'Error')
            and ' ' not in ticker and '*' not in ticker)


def yahoo_symbol(ticker):
    '''13F mappings write share classes as BRK/B and warrants as CVE/WS; Yahoo wants BRK-B and CVE-WT.'''
    if ticker.endswith('/WS'):
        return ticker[:-3] + '-WT'
    return ticker.replace('/', '-')


class _Pacer:
    '''Spaces out requests across threads and makes everyone wait when Yahoo says stop.'''

    def __init__(self, per_second):
        self.interval = 1.0 / per_second
        self.next_slot = 0.0
        self.lock = threading.Lock()

    def wait(self):
        with self.lock:
            slot = max(self.next_slot, time.monotonic())
            self.next_slot = slot + self.interval
        time.sleep(max(0.0, slot - time.monotonic()))

    def back_off(self, seconds):
        '''Returns True for the first thread to report a block, so it is only logged once.'''
        with self.lock:
            resume = time.monotonic() + seconds
            if self.next_slot >= resume - seconds * 0.5:
                return False
            self.next_slot = resume
            self.interval *= 1.3
            return True


class YahooUnavailable(RuntimeError):
    pass


def _with_all_splits(closes, splits):
    '''Yahoo applies some splits late or only in part: not to the first days after the split, only to the prices of
    the same year, or not at all. The price then jumps by just that much, as if one new share for 20 old ones were a
    gain of 1,900%.'''
    def jumps(day, factor):
        if not 0 < day < len(closes) or closes.iloc[day - 1:day + 1].min() <= 0:
            return False
        jump = np.log(closes.iloc[day] / closes.iloc[day - 1])
        return abs(jump - np.log(factor)) < min(0.35, abs(jump))

    for date, split in splits[splits > 0].items():
        on_the_day, new_year = closes.index.searchsorted([date, pd.Timestamp(date.year, 1, 1)])
        if closes.index[-1] - date < pd.Timedelta(days=400) and jumps(new_year, 1 / split):
            first, end = 0, new_year
        elif abs(np.log(split)) >= np.log(4):  # smaller jumps can also be news
            end = next((day for day in range(on_the_day - 2, on_the_day + 6) if jumps(day, 1 / split)), 0)
            first = next((day for day in range(end - 1, end - 6, -1) if jumps(day, split)), 0)
            if not first and end > on_the_day + 1:
                continue  # the share did rise that much some days later
        else:
            continue
        closes = pd.concat([closes[:first], closes[first:end] / split, closes[end:]])
    return closes


def _closes_for(ticker, start, end, pacer, status):
    symbol = yahoo_symbol(ticker)
    for attempt in range(8):
        pacer.wait()
        try:
            data = yf.Ticker(symbol).history(start=start, end=end, auto_adjust=True, actions=True)
        except YFRateLimitError:
            pause = 120 * (attempt + 1)
            if pacer.back_off(pause):
                status(f'  Yahoo rate limit: pausing {pause}s, then {1 / pacer.interval:.1f} requests/s')
            continue
        except Exception:
            return None  # unknown or delisted symbol
        if data is None or data.empty:
            return None
        data.index = pd.to_datetime(data.index).tz_localize(None).normalize()
        closes = data['Close'].dropna()
        if closes.empty:
            return None
        return _with_all_splits(closes[~closes.index.duplicated(keep='last')], data['Stock Splits']).rename(ticker)
    raise YahooUnavailable('Yahoo kept refusing requests; try again later')


def fetch_closes(tickers, start, end=None, on_ticker=None, status=print):
    '''Adjusted closes for many tickers, one column each, in the order given.

    Tickers Yahoo does not know are left out. A rate limit is waited out, and if it never
    clears this raises instead of passing the gap off as "these companies do not exist".
    Pass on_ticker(series) to handle each ticker as it arrives instead of collecting them.
    '''
    tickers = list(dict.fromkeys(t for t in tickers if is_priceable(t)))
    yf.config.debug.hide_exceptions = False
    # yfinance looks up each new symbol's time zone with an extra request. These are all
    # US listings, so filling that in up front halves the load on Yahoo.
    tz_cache = yf.cache.get_tz_cache()
    for t in tickers:
        if tz_cache.lookup(yahoo_symbol(t)) is None:
            tz_cache.store(yahoo_symbol(t), 'America/New_York')

    pacer = _Pacer(REQUESTS_PER_SECOND)
    found, series, step = 0, [], max(1, len(tickers) // 20)
    with concurrent.futures.ThreadPoolExecutor(max_workers=THREADS) as executor:
        jobs = [executor.submit(_closes_for, t, start, end, pacer, status) for t in tickers]
        try:
            for n, job in enumerate(jobs, 1):
                closes = job.result()
                if closes is not None:
                    found += 1
                    on_ticker(closes) if on_ticker else series.append(closes)
                if n % step == 0 or n == len(jobs):
                    status(f'  prices: {n}/{len(jobs)} tickers asked, {found} with data')
        except BaseException:
            executor.shutdown(cancel_futures=True)
            raise
    return pd.concat(series, axis=1).sort_index() if series else pd.DataFrame()


def update_benchmark():
    '''The S&P 500 with dividends since 1999, also saved for the charts of the funds on the website.
    None if Yahoo has no data; the saved file stays as it is then.'''
    closes = fetch_closes([BENCHMARK_TOTAL_RETURN], FULL_HISTORY_START)
    if closes.empty:
        return None
    closes = closes[BENCHMARK_TOTAL_RETURN].tz_localize('UTC').rename('SP500_total_return')
    closes = closes[closes.index < pd.Timestamp.now(tz='UTC').normalize()]  # today's is not final yet
    closes.to_csv(BENCHMARK_PATH, index_label='date', date_format='%Y-%m-%d', float_format='%.2f')
    return closes


def price_path(ticker):
    return os.path.join(PRICE_DIR, f"{ticker.replace('/', '_')}.csv")


def download_price_history(tickers, start=FULL_HISTORY_START, max_age_hours=20, status=print):
    '''Refresh ./data/historical/{ticker}.csv for a full recompute. Files newer than
    max_age_hours are kept, so an interrupted run can simply be started again. A ticker that
    Yahoo does not know gets an empty file, or it would be asked about every time.'''
    os.makedirs(PRICE_DIR, exist_ok=True)
    fresh_after = time.time() - max_age_hours * 3600
    wanted = list(dict.fromkeys([CALENDAR_TICKER, BENCHMARK_TOTAL_RETURN]
                                + [t for t in tickers if is_priceable(t)]))
    todo = [t for t in wanted
            if not os.path.exists(price_path(t)) or os.path.getmtime(price_path(t)) < fresh_after]
    status(f'Prices: {len(wanted) - len(todo)} tickers already fresh, {len(todo)} to download')

    def save(closes):
        closes.rename('close').to_csv(price_path(closes.name), index_label='date', float_format='%.6g')

    if todo:
        fetch_closes(todo, start, on_ticker=save, status=status)
        for ticker in todo:
            if not os.path.exists(price_path(ticker)):
                save(pd.Series(dtype=float, name=ticker))

![HedgeSage Logo](logo.png)
# [HedgeSage](https://denk1k.github.io/hedgesage/)
A free and open-source hedge fund position aggregator and investment simulator
## ✨ It uses 13F filings to:
* Aggregate current hedge fund positions
* Backtest the funds' original performance
* Simulate returns that would have been achieved by copying the hedge funds' positions
  * With manager-weighted allocation
  * With manager-weighted allocation and investment value scaled to 100% of the portfolio
* Compare each fund with the S&P 500, dividends included
* And shows all of this within a simple, neat and minimal UI :)

## 🚀 Running yourself is very simple:
* Clone the repo. 
* Install the dependencies using `pip install -r requirements.txt`.
* To update live allocations, run `python runner_update_allocations.py`. The SEC asks automated clients to say who they are: set `SEC_USER_AGENT` to your name and email address.
* To bring the backtests up to date, run `python runner_incremental_backtests.py` (minutes)
* To recompute them from scratch, run `python runner_do_backtests.py` (one to two hours)
* To run the tests, run `python -m unittest discover tests`
* To run the UI live, run `cd site_src && npm run dev`
* To build the UI in the `docs` directory, run `cd site_src && npm run build`


## 📊 How it works:
* Every day, [a GitHub Action](.github/workflows/daily_fetch.yml) runs `runner_update_allocations.py`, which asks the SEC for new filings of every fund in `top_funds.json` using `fetch_hedge_fund_allocations.py`. The live allocations are saved to `./sec/allocations`, all filings to `./sec/past_allocations`, and the ticker of every CUSIP to `./sec/cusip_conversion_table.json`.
* Until mid-2013, filings were plain text and every fund laid out its table in its own way. `text_filings.py` reads them.
* Options are left out, because a put would make a fund that bets against a stock look like one that owns it. Some funds do not mark their options, but the security code, the name or the class of the security gives them away.
* Of a report that was filed more than once, the site uses the first version with holdings, or a complete correction of it that came within 45 days. Funds may keep some holdings secret at first and add them later. A copied portfolio only buys those once they are filed. The weekly job only looks at the last 200 days, so additions to older reports reach the backtests when they are recomputed from scratch.
* `./sec/filing_corrections.json` lists the filings that have the wrong date, cannot be used, are wrong about what they change, or give a security the code of another one, and why. A few of these reports were completed by hand.
* Funds make typing mistakes, such as one value in dollars in a table in thousands, a value without its first digit, or a bond at 100 times what it is worth. `filing_values.py` corrects values that cannot be right, by comparing them with what the other funds report for the same security.
* Every Saturday, [another one](.github/workflows/weekly_backtests.yml) runs `runner_incremental_backtests.py`, which continues the backtests in `./sec/backtests` with the latest prices and filings. Started by hand, it can also recompute everything (`runner_do_backtests.py`). The simulation itself is in `backtester.py`.
* Prices come from Yahoo through `data_downloader.py`. Yahoo forgets companies that were taken over or went bankrupt, so for those `filing_prices.py` uses the quarter-end prices in the filings themselves: the reported value divided by the number of shares.
* The walk-forward test (`runner_do_point_in_time_backtests.py`) checks whether picking funds by their past results works. Every quarter it picks the ten best funds, using only what was known on that day, holds them until the next quarter and compares the result with the S&P 500. It also saves the index to `./sec/sp500_total_return.csv`, for the charts of the individual funds.
* The HedgeSage UI is built using [Svelte](https://svelte.dev/) and plain CSS, without a component library: colours, sizes and fonts are in `site_src/src/tokens.css`, buttons, fields and tables in `base.css` next to it. The charts are plain SVG, with the scales from [D3](https://d3js.org/). It acts merely as a front-end to the information stored in this repository. The builds are targeting the `docs` directory for simplicity in use with GitHub Pages.

## TODO:
-   [x] Implement fund searching functionality by name/cik
-   [x] Filtering based on annualized returns
-   [x] Allow to retrieve 13F data from .txt files, letting backtests through years earlier than 2013.
-   [ ] Allow for inclusion and downloading of non-stock tickers for the backtests
-   [ ] Unified performance rating
-   [ ] Allocations last update date
-   [ ] Saving portfolios with automatic update checking
-   [ ] Latest allocations update section
-   [ ] Stock ownership information
-   [ ] Adjust extreme volatility data sanity checks
-   [x] Comparison versus benchmarks
-   [x] Incremental backtest updates
-   [ ] Allocations table sorting/searching
-   [x] Search in portfolio creation
-   [ ] Load/unload cards in the list as the user scrolls (?)
-   [ ] Politician tracking
-   [ ] Biggest daily returns of the funds
-   [ ] Special page for each fund (SEO)
-   [x] Portfolio builder
-   [x] Fix the live allocations retriever (basically copy functionality from the past allocations retriever)
-   [x] Prevent rate limits from sec.gov
-   [x] There is an inefficiency in `runner_do_backtests.py`, as the allocations fetching is done twice
-   [x] Make backtests runnable on GitHub Actions
-   [x] Allow to export allocations as a CSV
-   [x] Add link to repo
-   [ ] Show when allocations were last changed
-   [x] Improve the portfolio builder UX - instead of a drawer allowing you to select portfolios, instead there should be a + button on every one of the hedge fund cards, which will add the portfolio to the portfolio builder, which in of itself could be a drawer containing just the selected portfolios instead. This is better, because that would make better use of the feature-rich cards that the user would look at anyways and avoid the use of the clumsy checkboxes

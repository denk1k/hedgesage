<script lang="ts">
    import ChevronLeft from '@lucide/svelte/icons/chevron-left';
    import ChevronRight from '@lucide/svelte/icons/chevron-right';
    import { onMount } from 'svelte';
    import { browser } from '$app/environment';
    import { goto } from '$app/navigation';
    import { base } from '$app/paths';
    import { page } from '$app/state';
    import Header from '$lib/components/Header.svelte';
    import WalkForwardChart from '$lib/components/WalkForwardChart.svelte';
    import { formatDate, formatMoney, formatPercent, formatRatio, fundName, isLoss, loadJson, loadText, parseSeries } from '$lib/data';

    let { data } = $props();

    let result = $state.raw({ meta: data.meta, points: parseSeries(data.values) });
    const meta = $derived(result.meta);
    const quarters = $derived(meta.windows);

    onMount(async () => {
        try {
            const [meta, values] = await Promise.all([
                loadJson('sec/pit_etf_meta.json'),
                loadText('sec/pit_etf_backtest_values.csv')
            ]);
            if (meta.end_date > result.meta.end_date) result = { meta, points: parseSeries(values) };
        } catch {
            // Offline or GitHub is down: the page keeps the numbers it was built with, and shows their date.
        }
    });

    // The quarter is part of the address, so a view can be shared.
    const selected = $derived.by(() => {
        const wanted = browser && page.url.searchParams.get('quarter');
        const found = quarters.findIndex((q: any) => q.date === wanted);
        return found === -1 ? quarters.length - 1 : found;
    });
    const quarter = $derived(quarters[selected]);

    const select = (i: number) => goto(`?quarter=${quarters[i].date}`, { replaceState: true, noScroll: true, keepFocus: true });

    const change = (value: number) => formatPercent(value, 1, 'exceptZero');
    const portfolioReturn = (q: any) => q.value_end / q.value_start - 1;
    const period = (q: any) => `${formatDate(q.date)} to ${formatDate(q.end_date)}`;

    const comparison = $derived(
        [
            ['Total return', 'total_return', change],
            ['Return per year', 'annualized_return', change],
            ['Sharpe ratio', 'sharpe_ratio', formatRatio],
            ['Deepest fall', 'max_drawdown', change]
        ].map(([label, key, format]: any) => ({
            label,
            portfolio: format(meta.backtest_results[key]),
            index: format(meta.benchmark_results[key])
        }))
    );
    const filter = $derived(meta.config.filter);
</script>

<svelte:head>
    <title>Walk-forward test | HedgeSage</title>
</svelte:head>

<Header />

<main class="container">
    <section class="intro">
        <div>
            <h1>Walk-forward test</h1>
            <p>
                What if you had picked funds with this site’s filter all along? Every quarter, this portfolio copies the
                {meta.config.top_n_funds} funds that ranked best that day, judged only by what was public at the time.
            </p>
            <p>
                Since {formatDate(meta.start_date, { dateStyle: 'long' })} it turned
                {formatMoney(meta.config.initial_investment)} into {formatMoney(meta.backtest_results.final_portfolio_value)}. The S&P
                500 with dividends turned it into {formatMoney(meta.benchmark_results.final_portfolio_value)}.
            </p>
        </div>
        <table>
            <thead>
                <tr>
                    <th><span class="visually-hidden">Figure</span></th>
                    <th class="number">Walk-forward</th>
                    <th class="number">S&P 500 with dividends</th>
                </tr>
            </thead>
            <tbody>
                {#each comparison as { label, portfolio, index }}
                    <tr>
                        <th scope="row" class="muted">{label}</th>
                        <td class="number main">{portfolio}</td>
                        <td class="number">{index}</td>
                    </tr>
                {/each}
            </tbody>
        </table>
    </section>

    <section>
        <WalkForwardChart points={result.points} {quarters} {selected} onselect={select} />
    </section>

    <section>
        <div class="bar">
            <h2>Funds held</h2>
            <button class="button icon" type="button" aria-label="Previous quarter" disabled={selected === 0} onclick={() => select(selected - 1)}>
                <ChevronLeft size={18} />
            </button>
            <select class="field" aria-label="Quarter" value={selected} onchange={(event) => select(+event.currentTarget.value)}>
                {#each quarters.map((q: any, i: number) => [i, q]).reverse() as [i, q] (q.date)}
                    <option value={i}>{period(q)}</option>
                {/each}
            </select>
            <button
                class="button icon"
                type="button"
                aria-label="Next quarter"
                disabled={selected === quarters.length - 1}
                onclick={() => select(selected + 1)}
            >
                <ChevronRight size={18} />
            </button>
        </div>

        <p>
            The portfolio returned {change(portfolioReturn(quarter))} in this period and the S&P 500 {change(quarter.benchmark_return)}.
            {quarter.num_qualified} of {meta.num_funds_screened} funds passed the filter on {formatDate(quarter.date)}.
        </p>

        {#if quarter.selected.length}
            <table class="held">
                <thead>
                    <tr>
                        <th>Fund</th>
                        <th class="number">Share</th>
                        <th class="number wide">Sharpe ratio then</th>
                        <th class="number wide">Invested</th>
                        <th class="number wide">Worth at the end</th>
                        <th class="number">Return</th>
                    </tr>
                </thead>
                <tbody>
                    {#each quarter.selected as fund (fund.cik)}
                        <tr>
                            <th scope="row"><a href="{base}/funds/{fund.cik}">{fundName(fund.name)}</a></th>
                            <td class="number">{formatPercent(fund.weight)}</td>
                            <td class="number wide">{formatRatio(fund.sharpe)}</td>
                            <td class="number wide">{formatMoney(fund.value_start)}</td>
                            <td class="number wide">{formatMoney(fund.value_end)}</td>
                            <td class="number main" class:loss={isLoss(change(fund.fund_return))}>{change(fund.fund_return)}</td>
                        </tr>
                    {/each}
                </tbody>
            </table>
        {:else}
            <p>No fund passed the filter on this date, so the money stayed in cash.</p>
        {/if}

        <details>
            <summary>All quarters as a table</summary>
            <table>
                <thead>
                    <tr>
                        <th>From</th>
                        <th class="number">Walk-forward</th>
                        <th class="number">S&P 500</th>
                        <th class="number">Lead</th>
                    </tr>
                </thead>
                <tbody>
                    {#each [...quarters].reverse() as q (q.date)}
                        <tr>
                            <th scope="row">{formatDate(q.date)}</th>
                            <td class="number">{change(portfolioReturn(q))}</td>
                            <td class="number">{change(q.benchmark_return)}</td>
                            <td class="number">{change(portfolioReturn(q) - q.benchmark_return)}</td>
                        </tr>
                    {/each}
                </tbody>
            </table>
        </details>
    </section>

    <section class="method">
        <div>
            <h2>How it works</h2>
            <ul>
                <li>
                    In mid-February, May, August and November, when the filings for the quarter are in, all funds go through the filter
                    on the home page: {filter.min_months / 12} years of filings without a long gap, a Sharpe ratio of at least
                    {filter.min_sharpe}, a Calmar ratio of at least {filter.min_calmar}, no fall deeper than
                    {formatPercent(-filter.max_drawdown, 0)}, and a return of at least {formatPercent(filter.min_annualized_return, 0)} a
                    year and {formatPercent(filter.min_total_return, 0)} in total.
                </li>
                <li>The {meta.config.top_n_funds} best by Sharpe ratio share the money in proportion to that ratio.</li>
                <li>Until the next date, each fund’s copied portfolio follows its filings on the day they are published.</li>
                <li>The test starts on the first of these dates on which at least {meta.config.min_qualifying_funds_at_start} funds passed.</li>
            </ul>
        </div>
        <div>
            <h2>What makes it look better or worse than real life</h2>
            <ul>
                <li>
                    Funds that have closed are on the list as far as their old SEC forms show that they were hedge funds. Any
                    that are missing flatter the result.
                </li>
                <li>Trading costs and taxes are not deducted.</li>
                <li>
                    For companies that have since been delisted, only the quarter-end prices in the filings are left. Their dividends are
                    missing, and bonds are treated as cash.
                </li>
                <li>Filings only show long positions in US-listed securities. Shorts, options and foreign shares are not copied.</li>
            </ul>
        </div>
    </section>

    <p class="muted note">Prices up to {formatDate(meta.end_date)}. Past results say nothing certain about future ones.</p>
</main>

<style>
    main {
        padding-block: var(--space-xl) var(--space-3xl);
    }
    section {
        margin-bottom: var(--space-2xl);
    }
    .intro {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 28rem);
        align-items: start;
        gap: var(--space-xl) var(--space-2xl);
        margin-bottom: var(--space-xl);
    }
    .intro table :is(th, td) {
        padding-block: var(--space-xs);
    }
    h1 ~ p {
        margin-top: var(--space-md);
        color: var(--color-ink-2);
    }
    .main {
        font-weight: 500;
    }
    .bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: var(--space-xs);
        margin-bottom: var(--space-md);
    }
    .bar h2 {
        margin-right: auto;
    }
    .bar select {
        font-variant-numeric: tabular-nums;
    }
    .held {
        margin-top: var(--space-md);
    }
    .held th {
        font-weight: 500;
    }
    .held thead th {
        font-weight: 400;
    }
    details {
        max-width: 48rem;
        margin-top: var(--space-md);
    }
    summary {
        width: fit-content;
        padding-block: var(--space-xs);
        color: var(--color-muted);
        cursor: pointer;
    }
    @media (hover: hover) {
        summary:hover {
            color: var(--color-ink);
        }
    }
    .method {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
        gap: var(--space-xl) var(--space-2xl);
    }
    ul {
        display: grid;
        gap: var(--space-sm);
        max-width: 68ch;
        margin: var(--space-md) 0 0;
        padding-left: 1.1em;
        color: var(--color-ink-2);
    }
    li::marker {
        color: var(--color-muted);
    }
    .note {
        font-size: var(--text-sm);
    }
    @media (max-width: 60rem) {
        .intro,
        .method {
            grid-template-columns: minmax(0, 1fr);
        }
    }
    @media (max-width: 40rem) {
        main {
            padding-top: var(--space-lg);
        }
        .wide {
            display: none;
        }
        .bar h2 {
            width: 100%;
        }
        .bar select {
            flex: 1;
            min-width: 0;
            padding: 0 var(--space-lg) 0 var(--space-xs);
            font-size: var(--text-sm);
        }
        .intro th:last-child {
            white-space: normal;
        }
        .intro [scope='row'] {
            white-space: nowrap;
        }
    }
</style>

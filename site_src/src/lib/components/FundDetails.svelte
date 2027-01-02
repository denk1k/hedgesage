<script lang="ts">
    import Plus from '@lucide/svelte/icons/plus';
    import CloseIcon from '@lucide/svelte/icons/x';
    import { onMount } from 'svelte';
    import { base } from '$app/paths';
    import { formatDate, formatPercent, fundName, isLoss, loadBacktest, loadFundsAndMeta, type Fund, type Point } from '$lib/data';
    import { figureKeys, figures, metricKeys, metrics, type Metric } from '$lib/metrics';
    import { chosen, toggle } from '$lib/portfolio.svelte';
    import BacktestChart from './BacktestChart.svelte';
    import Figures from './Figures.svelte';
    import Header from './Header.svelte';
    import Holdings from './Holdings.svelte';

    type Props = { cik: string; fund: Fund; meta?: Record<string, any> };
    let { cik, fund: known, meta: knownMeta }: Props = $props();
    let fund = $state.raw(known);
    let meta = $state.raw(knownMeta);
    const name = $derived(fundName(fund.name));
    const results = $derived(fund.backtest_results);

    let points = $state.raw<Point[]>();
    let hasFailed = $state(false);
    let metric = $state<Metric>('copy');

    async function load() {
        hasFailed = false;
        try {
            points = await loadBacktest(cik);
        } catch {
            hasFailed = true;
        }
    }

    // A new fund can get its first results after this page was built.
    const hasResults = $derived(!!results);
    $effect(() => {
        if (hasResults) load();
    });
    onMount(async () => {
        try {
            const [funds, allocationsMeta] = await loadFundsAndMeta();
            fund = funds[cik] ?? fund;
            meta = allocationsMeta[cik] ?? meta;
        } catch (e) {
            console.error('Showing the data this page was built with:', e);
        }
    });

    // Every period ends on the last day with a price.
    const periods = { all: 'All time', '1y': '1 year', '30d': '30 days', '7d': '7 days' };
    type Period = keyof typeof periods;
    let period = $state<Period>('all');

    function within(period: Period) {
        if (!points || period === 'all') return points ?? [];
        const start = new Date(points[points.length - 1].date);
        if (period === '1y') start.setUTCFullYear(start.getUTCFullYear() - 1);
        else start.setUTCDate(start.getUTCDate() - parseInt(period));
        return points.filter(({ date }) => date >= start);
    }

    function gain(period: Period): number | null {
        if (period === 'all') return results![`total_return_${metric}`];
        const values = within(period).flatMap((point) => point[`PortfolioValue_${metric}`] ?? []);
        return values.length ? values[values.length - 1] / values[0] - 1 : null;
    }
</script>

<svelte:head>
    <title>{name} | HedgeSage</title>
</svelte:head>

<Header />

<main class="container">
    <a class="back" href="{base}/">All funds</a>
    <div class="title">
        <div>
            <h1>{name}</h1>
            <p class="muted">
                <span>CIK {[cik, ...(fund.other_ciks ?? [])].join(', ')}.</span>
                {#if fund.earliest_filing_date}<span>Reports since {formatDate(fund.earliest_filing_date)}.</span>{/if}
            </p>
        </div>
        {#if results}
            <button class="button" type="button" onclick={() => toggle(cik, fund, meta?.practical_update_date)}>
                {#if chosen.has(cik)}<CloseIcon size={18} />Remove from portfolio{:else}<Plus size={18} />Add to portfolio{/if}
            </button>
        {/if}
    </div>

    {#if results}
        <table class="strategies">
            <thead>
                <tr>
                    <th>Strategy</th>
                    <th></th>
                    {#each figureKeys as key}<th class="number">{figures[key].label}</th>{/each}
                </tr>
            </thead>
            <tbody>
                {#each metricKeys as key}
                    <tr class:selected={key === metric}>
                        <th scope="row">
                            <label>
                                <input type="radio" name="strategy" value={key} bind:group={metric} />
                                {metrics[key].label}
                                <span class="key" style:background={metrics[key].color}></span>
                            </label>
                        </th>
                        <td class="explanation">{metrics[key].explanation}</td>
                        <Figures {fund} metric={key} />
                    </tr>
                {/each}
            </tbody>
        </table>

        <section aria-label="Growth">
            <fieldset>
                <legend class="visually-hidden">Period</legend>
                {#each Object.entries(periods) as [key, label]}
                    {@const change = points || key === 'all' ? gain(key as Period) : undefined}
                    {@const text = change === undefined ? '…' : change === null ? 'N/A' : formatPercent(change, key === 'all' ? 0 : 1, 'exceptZero')}
                    <label>
                        <input type="radio" name="period" value={key} bind:group={period} />
                        {label}
                        <b class:loss={isLoss(text)}>{text}</b>
                    </label>
                {/each}
            </fieldset>

            <div class="growth">
                {#if hasFailed}
                    <p role="alert">The chart could not be loaded.</p>
                    <button class="button" type="button" onclick={load}>Retry</button>
                {:else if points}
                    <BacktestChart points={within(period)} selected={metric} tall />
                {:else}
                    <p class="muted">Loading the chart…</p>
                {/if}
            </div>
        </section>
    {:else}
        <p class="none">None of this fund’s reports lists holdings that could be copied, so there is nothing to show yet.</p>
    {/if}

    {#if meta?.practical_update_date || results}
        <section>
            <h2>Holdings</h2>
            <Holdings {cik} reported={meta?.practical_update_date}>
                {#if meta?.technical_update_date}Last checked on {formatDate(meta.technical_update_date)}.{/if}
            </Holdings>
        </section>
    {/if}
</main>

<style>
    main {
        padding-block: var(--space-lg) var(--space-3xl);
    }
    .back {
        display: inline-block;
        margin-bottom: var(--space-md);
        padding-block: var(--space-2xs);
        color: var(--color-muted);
        font-size: var(--text-sm);
    }
    .title {
        display: flex;
        flex-wrap: wrap;
        align-items: start;
        justify-content: space-between;
        gap: var(--space-md) var(--space-xl);
    }
    h1 + p {
        margin-top: var(--space-xs);
    }
    h1 + p span {
        display: inline-block;
    }
    .none {
        margin-top: var(--space-xl);
    }
    section {
        margin-top: var(--space-xl);
    }

    .strategies {
        margin-top: var(--space-xl);
    }
    .strategies tr > :global(*) {
        vertical-align: top;
    }
    .strategies label {
        display: flex;
        align-items: center;
        gap: var(--space-xs);
        font-weight: 500;
        white-space: nowrap;
        cursor: pointer;
    }
    .explanation {
        color: var(--color-muted);
        font-size: var(--text-sm);
        line-height: 1.45;
    }
    .strategies tbody tr:not(.selected) > :global(*) {
        color: var(--color-muted);
    }

    fieldset {
        display: flex;
        flex-wrap: wrap;
        gap: var(--space-xs) var(--space-lg);
        margin: 0 0 var(--space-lg);
        padding: 0;
        border: 0;
    }
    fieldset label {
        position: relative;
        display: grid;
        padding-bottom: var(--space-2xs);
        border-bottom: 2px solid transparent;
        color: var(--color-muted);
        font-size: var(--text-sm);
        cursor: pointer;
    }
    fieldset b {
        color: var(--color-ink);
        font-size: var(--text-xl);
        font-weight: 500;
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
    }
    fieldset b.loss {
        color: var(--color-loss);
    }
    fieldset label:has(:checked) {
        border-color: var(--color-ink);
        color: var(--color-ink);
    }
    fieldset label:has(:focus-visible) {
        outline: 2px solid var(--color-focus);
        outline-offset: 2px;
    }
    fieldset input {
        position: absolute;
        width: 1px;
        height: 1px;
        opacity: 0;
    }
    .growth {
        min-height: 433px;
    }
    .growth .button {
        margin-top: var(--space-sm);
    }

    h2 {
        margin-bottom: var(--space-xs);
    }

    @media (max-width: 60rem) {
        .strategies thead {
            display: none;
        }
        .strategies,
        .strategies tbody {
            display: block;
        }
        .strategies tr {
            display: flex;
            flex-wrap: wrap;
            gap: var(--space-xs) var(--space-sm);
            padding-block: var(--space-md);
            border-bottom: 1px solid var(--color-rule);
        }
        .strategies th,
        .strategies .explanation {
            padding: 0;
            border: 0;
        }
        .strategies th,
        .strategies .explanation {
            flex: 0 0 100%;
        }
        .strategies .explanation {
            order: 1;
        }
        .growth {
            min-height: 459px;
        }
    }
    @media (max-width: 40rem) {
        fieldset {
            justify-content: space-between;
            gap: var(--space-xs);
        }
        fieldset b {
            font-size: var(--text-lg);
        }
        .growth {
            min-height: 385px;
        }
    }
</style>

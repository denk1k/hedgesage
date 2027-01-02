<script lang="ts">
    import SearchIcon from '@lucide/svelte/icons/search';
    import { onMount } from 'svelte';
    import { browser } from '$app/environment';
    import { page } from '$app/state';
    import FundTable from '$lib/components/FundTable.svelte';
    import Header from '$lib/components/Header.svelte';
    import Pages from '$lib/components/Pages.svelte';
    import StrategySwitch from '$lib/components/StrategySwitch.svelte';
    import { loadFundsAndMeta, type Fund } from '$lib/data';
    import { none, passes, usual, usuallyJudgedOn, type Limits } from '$lib/filter';
    import { figureKeys, figures, metricKeys, metrics, type Figure, type Metric } from '$lib/metrics';

    let { data } = $props();

    // Only the funds that pass the usual filter, until the others are loaded.
    let funds = $state.raw<Record<string, Fund>>(data.funds);
    let meta = $state.raw<Record<string, any>>(data.allocationsMeta);
    let others = $state<'loading' | 'here' | 'missing'>('loading');
    async function loadOthers() {
        others = 'loading';
        try {
            [funds, meta] = await loadFundsAndMeta();
            others = 'here';
        } catch (e) {
            others = 'missing';
            console.error('Showing the data this page was built with:', e);
        }
    }
    onMount(loadOthers);

    let metric = $state<Metric>('copy_scaled');
    let sort = $state<Figure>('sharpe_ratio');
    let search = $state('');

    let limits = $state({ ...usual });
    let judgedOn = $state<Metric>(usuallyJudgedOn);
    let isFilterOpen = $state(false); // only matters on phones

    const isCleared = $derived(browser && page.url.searchParams.get('filters') === 'clear');
    $effect(() => {
        if (isCleared) limits = { ...none };
    });

    const tested = $derived(Object.entries(funds).filter(([, fund]) => fund.backtest_results));
    const total = $derived(others === 'here' ? tested.length : data.total);
    const isUsual = $derived(judgedOn === usuallyJudgedOn && Object.entries(usual).every(([key, limit]) => limits[key as keyof Limits] === limit));
    const ranked = $derived(
        tested
            .filter(([, fund]) => passes(fund.backtest_results!, limits, judgedOn))
            .sort(([, a], [, b]) => b.backtest_results![`${sort}_${metric}`] - a.backtest_results![`${sort}_${metric}`])
    );
    const ranks = $derived(new Map(ranked.map(([cik], i) => [cik, i + 1])));

    const matches = ([cik, { name, other_ciks = [] }]: [string, Fund]) =>
        [name.toLowerCase(), cik, ...other_ciks].some((text) => text.includes(search.trim().toLowerCase()));
    const found = $derived(search.trim() ? ranked.filter(matches) : ranked);

    const PER_PAGE = 24;
    const lastPage = $derived(Math.max(1, Math.ceil(found.length / PER_PAGE)));
    const currentPage = $derived(Math.min(lastPage, Math.max(1, Math.trunc(Number(browser && page.url.searchParams.get('page')) || 1))));
    const rows = $derived(found.slice((currentPage - 1) * PER_PAGE, currentPage * PER_PAGE));

    const pageLink = (to: number) => `?page=${to}${isCleared ? '&filters=clear' : ''}`;
</script>

<svelte:head>
    <title>Hedge Fund Backtesting and Portfolio Creation | HedgeSage</title>
    {#if currentPage > 1}
        <link rel="prev" href="https://denk1k.github.io/hedgesage/?page={currentPage - 1}" />
    {/if}
    {#if currentPage < lastPage}
        <link rel="next" href="https://denk1k.github.io/hedgesage/?page={currentPage + 1}" />
    {/if}
</svelte:head>

{#snippet limit(key: keyof Limits, id: string, step: number, label: string, unit = '')}
    <span class="limit"><input class="field number" {id} type="number" min="0" {step} placeholder="any" aria-label={label} bind:value={limits[key]} />{unit}</span>
{/snippet}

<Header />

<main class="container">
    <div class="intro">
        <div>
            <h1>Which hedge funds were worth copying?</h1>
            <p>
                Large investment managers in the US must report their stock holdings every quarter. HedgeSage replays those
                reports to show what buying the same shares would have returned.
            </p>
        </div>

        <section aria-label="Filter">
            <p class="sentence" class:open={isFilterOpen}>
                Show funds with at least {@render limit('months', 'min-months', 1, 'Months of filings, at least')} months of filings
                that returned at least {@render limit('total', 'min-return', 10, 'Total return in percent, at least', '%')} in total
                and {@render limit('annualized', 'min-annualized-return', 1, 'Return per year in percent, at least', '%')} a year,
                with a Sharpe ratio of at least {@render limit('sharpe', 'min-sharpe', 0.1, 'Sharpe ratio, at least', ',')} a Calmar
                ratio of at least {@render limit('calmar', 'min-calmar', 0.05, 'Calmar ratio, at least')} and no fall deeper than
                {@render limit('fall', 'max-drawdown', 5, 'Deepest fall in percent, at most', '%,')}
                <span class="limit">
                    judged on
                    <select class="field" aria-label="Strategy the filter looks at" bind:value={judgedOn}>
                        {#each metricKeys as key}<option value={key}>{metrics[key].label}</option>{/each}
                    </select>
                </span>
            </p>
            <p class="result">
                <span role="status">
                    {#if isUsual || others === 'here'}
                        {ranked.length === total ? 'All' : `${ranked.length} of`} {total} funds pass this filter.
                    {:else if others === 'loading'}
                        Loading all {total} funds…
                    {:else}
                        Only the funds that pass the usual filter could be loaded.
                    {/if}
                </span>
                {#if others === 'missing'}
                    <button class="link" type="button" onclick={loadOthers}>Load the others</button>
                {/if}
                <button class="link toggle" type="button" aria-expanded={isFilterOpen} onclick={() => (isFilterOpen = !isFilterOpen)}>
                    {isFilterOpen ? 'Close the filter' : 'Change the filter'}
                </button>
                {#if Object.values(limits).some((value) => value !== null)}
                    <button class="link" type="button" onclick={() => (limits = { ...none })}>Clear it</button>
                {:else}
                    <button class="link" type="button" onclick={() => (limits = { ...usual })}>Restore it</button>
                {/if}
            </p>
        </section>
    </div>

    <div class="controls">
        <StrategySwitch bind:value={metric} />
        <label class="sort">
            Sort by
            <select class="field" bind:value={sort}>
                {#each figureKeys as key}<option value={key}>{figures[key].label}</option>{/each}
            </select>
        </label>
        <label class="search">
            <SearchIcon size={16} aria-hidden="true" />
            <input class="field" type="search" placeholder="Name or CIK" aria-label="Search the funds by name or CIK" bind:value={search} />
        </label>
    </div>

    {#if rows.length}
        <FundTable funds={rows} {ranks} {meta} {metric} sortedBy={sort} onsort={(figure) => (sort = figure)} />
        {#if lastPage > 1}
            <Pages current={currentPage} last={lastPage} href={pageLink} />
        {/if}
    {:else if others !== 'here'}
        <div class="empty">
            <p class="muted">{others === 'loading' ? `Loading all ${total} funds…` : 'The other funds could not be loaded.'}</p>
        </div>
    {:else}
        {@const hidden = tested.filter(matches).length}
        <div class="empty">
            <h2>{search.trim() ? `No fund matching “${search.trim()}” passes the filter` : 'No fund passes this filter'}</h2>
            {#if search.trim() && !hidden}
                <p class="muted">There is none among the {tested.length} funds either. Try a shorter part of the name.</p>
                <button class="button" type="button" onclick={() => (search = '')}>Clear the search</button>
            {:else}
                <p class="muted">
                    {search.trim() ? `The filter hides ${hidden} matching ${hidden === 1 ? 'fund' : 'funds'}.` : 'Lower one of its limits, or clear it to see every fund.'}
                </p>
                <button class="button" type="button" onclick={() => (limits = { ...none })}>Clear the filter</button>
            {/if}
        </div>
    {/if}
</main>

<style>
    main {
        padding-block: var(--space-xl) var(--space-3xl);
    }
    .intro {
        display: grid;
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
        gap: var(--space-xl) var(--space-2xl);
        margin-bottom: var(--space-xl);
    }
    h1 + p {
        max-width: 52ch;
        margin-top: var(--space-md);
        color: var(--color-ink-2);
    }
    .sentence {
        color: var(--color-ink-2);
        line-height: 2.4;
        text-wrap: wrap;
    }
    .limit {
        white-space: nowrap;
    }
    .sentence .field {
        height: 32px;
        padding: 0 var(--space-xs);
        color: var(--color-ink);
        line-height: 1;
        vertical-align: baseline;
    }
    .sentence input {
        width: 3.6em;
        margin-right: var(--space-3xs);
        text-align: center;
    }
    .sentence select {
        padding-right: var(--space-xl);
    }
    .result {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0 var(--space-md);
        margin-top: var(--space-xs);
    }
    .toggle {
        display: none;
    }
    .controls {
        display: grid;
        grid-template-columns: minmax(0, 1fr) 15rem;
        align-items: center;
        gap: var(--space-md) var(--space-lg);
        margin-bottom: var(--space-md);
    }
    .search {
        position: relative;
    }
    .search :global(svg) {
        position: absolute;
        top: 50%;
        left: var(--space-sm);
        z-index: 1;
        color: var(--color-muted);
        transform: translateY(-50%);
        pointer-events: none;
    }
    .search input {
        width: 100%;
        padding-left: 36px;
    }
    .sort {
        display: none;
        align-items: center;
        gap: var(--space-xs);
    }
    main :global(nav) {
        margin-top: var(--space-xl);
    }
    .empty {
        display: grid;
        justify-items: start;
        gap: var(--space-sm);
        padding-block: var(--space-2xl);
        border-top: 1px solid var(--color-edge);
    }
    @media (max-width: 60rem) {
        .intro {
            grid-template-columns: minmax(0, 1fr);
            gap: var(--space-lg);
        }
        .controls :global(.switch) {
            grid-column: 1 / -1;
        }
        .sort {
            display: flex;
        }
    }
    @media (max-width: 40rem) {
        main {
            padding-top: var(--space-lg);
        }
        .toggle {
            display: inline-flex;
        }
        .sentence:not(.open) {
            display: none;
        }
        .controls {
            grid-template-columns: minmax(0, 1fr);
        }
    }
</style>

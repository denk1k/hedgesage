<script lang="ts">
    import Check from '@lucide/svelte/icons/check';
    import ChevronDown from '@lucide/svelte/icons/chevron-down';
    import Plus from '@lucide/svelte/icons/plus';
    import type { ScaleLogarithmic, ScaleTime } from 'd3-scale';
    import { base } from '$app/paths';
    import { formatDate, fundName, loadBacktest, type Fund, type Point } from '$lib/data';
    import { metricKeys, metrics, type Figure, type Metric } from '$lib/metrics';
    import { chosen, toggle } from '$lib/portfolio.svelte';
    import BacktestChart from './BacktestChart.svelte';
    import Figures from './Figures.svelte';
    import GrowthLine from './GrowthLine.svelte';
    import Holdings from './Holdings.svelte';

    type Props = {
        cik: string;
        fund: Fund;
        meta: any;
        rank: number;
        metric: Metric;
        sortedBy: Figure;
        x: ScaleTime<number, number>;
        y: ScaleLogarithmic<number, number>;
        marks: Date[];
        hovered: Date | null;
    };
    let { cik, fund, meta, rank, metric, sortedBy, x, y, marks, hovered = $bindable() }: Props = $props();

    const name = $derived(fundName(fund.name));
    const isChosen = $derived(chosen.has(cik));
    let open = $state(false);

    let points = $state.raw<Point[]>();
    let hasFailed = $state(false);
    let request: AbortController | undefined;

    async function load() {
        hasFailed = false;
        request = new AbortController();
        try {
            points = await loadBacktest(cik, request.signal);
        } catch (e: any) {
            hasFailed = e.name !== 'AbortError';
        }
    }

    // A line loads when its row has been on or near the screen for a moment, so scrolling past costs nothing.
    function loadWhenSeen(row: HTMLElement) {
        let timer: ReturnType<typeof setTimeout>;
        const stop = () => {
            clearTimeout(timer);
            request?.abort();
        };
        const observer = new IntersectionObserver(
            ([{ isIntersecting }]) => {
                if (open) return; // its chart is needed below, even when this row has left the screen
                stop();
                if (isIntersecting && !points && !hasFailed) timer = setTimeout(load, 200);
            },
            { rootMargin: '300px 0px' }
        );
        observer.observe(row);
        return () => {
            observer.disconnect();
            stop();
        };
    }

    function follow(event: PointerEvent) {
        const box = (event.currentTarget as HTMLElement).getBoundingClientRect();
        hovered = x.invert(((event.clientX - box.left) / box.width) * 100);
    }
</script>

<tr class="fund" class:open {@attach loadWhenSeen}>
    <td class="rank muted">{rank}</td>
    <th scope="row"><a href="{base}/funds/{cik}">{name}</a></th>
    <td class="growth">
        {#if hasFailed}
            <p role="alert">The chart could not be loaded. <button class="link" type="button" onclick={load}>Retry</button></p>
        {:else}
            <!-- The button at the end of the row does the same for the keyboard. -->
            <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
            <div class="plot" onclick={() => (open = !open)} onpointermove={follow} onpointerleave={() => (hovered = null)}>
                <GrowthLine {points} {metric} {x} {y} {marks} {hovered} />
            </div>
        {/if}
    </td>
    <Figures {fund} {metric} {sortedBy} />
    <td class="actions">
        <button
            class="button icon bare"
            class:chosen={isChosen}
            type="button"
            aria-pressed={isChosen}
            aria-label="Add {name} to the portfolio"
            title={isChosen ? 'Remove from the portfolio' : 'Add to the portfolio'}
            onclick={() => toggle(cik, fund, meta?.practical_update_date)}
        >
            {#if isChosen}<Check size={24} />{:else}<Plus size={20} />{/if}
        </button>
        <button class="button icon bare edge" type="button" aria-expanded={open} aria-label="Details of {name}" onclick={() => (open = !open)}>
            <ChevronDown size={20} />
        </button>
    </td>
</tr>

{#if open}
    {#each metricKeys as key}
        <tr class="strategy">
            <td></td>
            <th scope="row"><span class="key" style:background={metrics[key].color}></span> {metrics[key].label}</th>
            <td class="rebalances muted">{metrics[key].rebalances}</td>
            <Figures {fund} metric={key} {sortedBy} />
            <td></td>
        </tr>
    {/each}
    <tr class="details">
        <td colspan="9">
            <div>
                <section>
                    {#if points}
                        <BacktestChart {points} selected={metric} />
                    {:else if !hasFailed}
                        <p class="muted">Loading the chart…</p>
                    {/if}
                </section>
                <section>
                    <Holdings {cik} reported={meta?.practical_update_date} compact>
                        {#if fund.earliest_filing_date}Reports since {formatDate(fund.earliest_filing_date)}.{/if}
                    </Holdings>
                </section>
            </div>
        </td>
    </tr>
{/if}

<style>
    .fund > :global(*),
    .strategy > :global(*) {
        height: 60px;
        padding-block: 0;
        vertical-align: middle;
    }
    .rank {
        padding: 0 0 0 var(--space-sm);
        font-size: var(--text-sm);
        font-variant-numeric: tabular-nums;
    }
    th {
        font-weight: 500;
        line-height: 1.25;
        text-wrap: balance;
    }
    .growth p {
        font-size: var(--text-sm);
    }
    .plot {
        position: relative;
        height: 60px;
        cursor: pointer;
        touch-action: pan-y;
    }
    .actions {
        text-align: right;
        white-space: nowrap;
    }
    .actions button:not(.chosen, :hover) {
        color: var(--color-muted);
    }
    .chosen :global(svg) {
        padding: var(--space-2xs);
        border-radius: 4px;
        background: var(--color-ink);
        color: var(--color-paper);
    }
    .edge :global(svg) {
        transition: transform var(--time-open) var(--ease-out);
    }
    .open .edge :global(svg) {
        transform: rotate(180deg);
    }

    /* An opened fund is one block: its rows share a ground and have no lines between them. */
    .open > :global(*),
    .strategy > :global(*),
    .details > td {
        border-color: transparent;
        background: var(--color-paper-2);
    }
    .strategy > :global(*) {
        height: 32px;
        color: var(--color-ink-2);
        font-size: var(--text-sm);
    }
    .strategy th {
        font-weight: 400;
    }
    .details > td {
        padding: var(--space-lg) var(--space-sm);
        border-color: var(--color-rule);
    }
    .details div {
        display: grid;
        grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
        gap: var(--space-xl);
        padding-left: var(--space-xl);
    }
    .details section {
        min-height: 359px;
    }

    /* Without room for columns: the name, its line below, and under that the figures with their labels. */
    @media (max-width: 60rem) {
        tr {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: var(--space-2xs) var(--space-sm);
            padding: var(--space-sm) 0 var(--space-md);
            border-bottom: 1px solid var(--color-rule);
        }
        .fund > :global(*),
        .strategy > :global(*),
        .details > td {
            height: auto;
            padding: 0;
            border: 0;
        }
        .fund > :global(.number) {
            order: 3;
        }
        .fund th {
            flex: 1;
        }
        .actions {
            order: 1;
        }
        .growth {
            flex: 0 0 100%;
            order: 2;
        }

        .open,
        .strategy,
        .details {
            margin-inline: calc(-1 * var(--gutter));
            padding-inline: var(--gutter);
            border-color: transparent;
            background: var(--color-paper-2);
        }
        .strategy {
            padding-block: 0 var(--space-md);
        }
        .strategy > :global(* > .label) {
            display: none;
        }
        .strategy > td:not(:global(.number)),
        .strategy > .rebalances {
            display: none;
        }
        .strategy th {
            flex: 0 0 100%;
        }
        .details > td {
            width: 100%;
        }
        .details div {
            grid-template-columns: minmax(0, 1fr);
            padding: 0;
        }
        .details section {
            min-height: 0;
        }
    }
</style>

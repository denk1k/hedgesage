<script lang="ts">
    import ArrowDown from '@lucide/svelte/icons/arrow-down';
    import { scaleLog, scaleUtc } from 'd3-scale';
    import { markDate } from '$lib/chart';
    import { formatDate, type Fund } from '$lib/data';
    import { figureKeys, figures, type Figure, type Metric } from '$lib/metrics';
    import FundRow from './FundRow.svelte';

    type Props = {
        funds: [string, Fund][];
        meta: Record<string, any>;
        metric: Metric;
        sortedBy: Figure;
        /** The place of each fund in the ranking, by CIK */
        ranks: Map<string, number>;
        onsort: (figure: Figure) => void;
    };
    let { funds, ranks, meta, metric, sortedBy, onsort }: Props = $props();

    // All growth lines share one time axis and one logarithmic scale, so the column can be read as one chart.
    const days = $derived([
        new Date(funds.map(([, fund]) => fund.backtest_results![`start_date_${metric}`]).sort()[0]),
        new Date(Object.values(meta).reduce((last, { technical_update_date: date }) => (date > last ? date : last), ''))
    ]);
    const x = $derived(scaleUtc(days, [0, 100]));
    const marks = $derived(x.ticks(4));
    // The deepest fall limits how far a line can have been below its start and above its end, so the scale is known before any line is loaded.
    const y = $derived.by(() => {
        const limits = funds.map(([, { backtest_results: results }]) => {
            const kept = Math.max(0.01, 1 + results![`max_drawdown_${metric}`]);
            return [kept, (1 + results![`total_return_${metric}`]) / kept];
        });
        return scaleLog([Math.min(...limits.map(([low]) => low)), Math.max(...limits.map(([, high]) => high))], [97, 3]);
    });

    let hovered = $state.raw<Date | null>(null);
</script>

<table>
    <colgroup>
        <col style:width="52px" />
        <col style:width="25%" />
        <col />
        {#each [96, 88, 84, 80, 104, 84] as width}<col style:width="{width}px" />{/each}
    </colgroup>
    <thead>
        <tr>
            <th><span class="visually-hidden">Rank</span></th>
            <th>Fund</th>
            <th class="growth">
                Growth, on the same scale for every fund
                <div class="axis" aria-hidden="true">
                    {#if hovered}
                        <span class="hovered" style:left="{x(hovered)}%">{formatDate(hovered)}</span>
                    {:else}
                        {#each marks as mark}
                            <span style:left="{x(mark)}%">{markDate(mark, days)}</span>
                        {/each}
                    {/if}
                </div>
            </th>
            {#each figureKeys as key}
                <th class="number" aria-sort={key === sortedBy ? 'descending' : undefined}>
                    <button type="button" onclick={() => onsort(key)}>
                        {#if key === sortedBy}<ArrowDown size={14} />{/if}{figures[key].label}
                    </button>
                </th>
            {/each}
            <th><span class="visually-hidden">Portfolio and details</span></th>
        </tr>
    </thead>
    <tbody>
        {#each funds as [cik, fund] (cik)}
            <FundRow {cik} {fund} meta={meta[cik]} rank={ranks.get(cik)!} {metric} {sortedBy} {x} {y} {marks} bind:hovered />
        {/each}
    </tbody>
</table>

<style>
    /* The rows reach a little past the text column, so an opened one has room around its content. */
    table {
        width: calc(100% + 2 * var(--space-sm));
        margin-inline: calc(-1 * var(--space-sm));
        table-layout: fixed;
    }
    thead {
        position: sticky;
        top: 0;
        z-index: var(--z-sticky);
        background: var(--color-paper);
    }
    th {
        vertical-align: bottom;
    }
    .axis {
        position: relative;
        height: 1.4em;
    }
    .axis span {
        position: absolute;
        transform: translateX(-50%);
        font-variant-numeric: tabular-nums;
    }
    .axis .hovered {
        color: var(--color-ink);
    }
    button {
        position: relative;
        margin: calc(-1 * var(--space-xs)) 0;
        padding: var(--space-xs) 0;
        border: 0;
        background: none;
        vertical-align: top;
        cursor: pointer;
    }
    /* Beside the label, so that the label stays above its numbers */
    button :global(svg) {
        position: absolute;
        top: 50%;
        right: calc(100% + var(--space-3xs));
        transform: translateY(-50%);
    }
    [aria-sort] {
        color: var(--color-ink);
        font-weight: 500;
    }
    @media (hover: hover) {
        button:hover {
            color: var(--color-ink);
        }
    }
    button:active {
        color: var(--color-ink-2);
    }
    @media (max-width: 60rem) {
        colgroup,
        thead {
            display: none;
        }
        table {
            display: block;
            width: 100%;
            margin: 0;
        }
        tbody {
            display: block;
        }
    }
</style>

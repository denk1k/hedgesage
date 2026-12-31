<!-- The table cells with the figures of one strategy. On narrow screens, where a table has no head, each one carries its label. -->
<script lang="ts">
    import { isLoss, type Fund } from '$lib/data';
    import { figureKeys, figures, type Figure, type Metric } from '$lib/metrics';

    let { fund, metric, sortedBy }: { fund: Fund; metric: Metric; sortedBy?: Figure } = $props();
</script>

{#each figureKeys as key}
    {@const value = fund.backtest_results?.[`${key}_${metric}`] ?? null}
    {@const text = value === null ? 'N/A' : figures[key].format(value)}
    <td class="number {key}" class:sorted={key === sortedBy} class:loss={key.endsWith('return') && isLoss(text)}>
        <span class="label">{figures[key].label}</span>
        {text}
    </td>
{/each}

<style>
    .sorted {
        font-weight: 500;
    }
    .label {
        display: none;
    }
    @media (max-width: 60rem) {
        /* In every row the same shares of the width, so the figures stand under each other. */
        td {
            flex: 1 1 0;
            padding: 0;
            border: 0;
            text-align: left;
        }
        .total_return,
        .max_drawdown {
            flex-grow: 1.35;
        }
        .label {
            display: block;
            color: var(--color-muted);
            font-size: var(--text-xs);
            font-weight: 400;
        }
    }
</style>

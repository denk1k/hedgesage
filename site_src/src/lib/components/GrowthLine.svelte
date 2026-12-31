<script lang="ts">
    import type { ScaleLogarithmic, ScaleTime } from 'd3-scale';
    import { line } from 'd3-shape';
    import { nearest } from '$lib/chart';
    import { formatPercent, type Point } from '$lib/data';
    import { metrics, type Metric } from '$lib/metrics';

    // The scales belong to the table: both count in percent of the cell, so no row has to be measured.
    type Props = {
        points?: Point[];
        metric: Metric;
        x: ScaleTime<number, number>;
        y: ScaleLogarithmic<number, number>;
        marks: Date[];
        hovered: Date | null;
    };
    let { points, metric, x, y, marks, hovered }: Props = $props();

    const key = $derived(`PortfolioValue_${metric}`);
    const known = $derived((points ?? []).filter((point) => point[key] !== null));
    const growth = (point: Point) => point[key] / known[0][key];
    const path = $derived(
        line<Point>(
            (point) => x(point.date),
            (point) => y(growth(point))
        )(known.filter((_, i) => i % 3 === 0 || i === known.length - 1))
    );
    // Nothing is marked before a fund's first day or after its last.
    const marked = $derived(
        hovered && known.length && hovered >= known[0].date && hovered <= known[known.length - 1].date ? nearest(known, hovered) : null
    );
</script>

<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    {#each marks as mark}
        <line class="mark" x1={x(mark)} x2={x(mark)} y1="0" y2="100" />
    {/each}
    {#if hovered}
        <line class="hovered" x1={x(hovered)} x2={x(hovered)} y1="0" y2="100" />
    {/if}
    {#if path}
        <path d={path} style:stroke={metrics[metric].color} />
    {/if}
</svg>
{#if marked}
    {@const left = x(marked.date)}
    <span class="dot" style:left="{left}%" style:top="{y(growth(marked))}%" style:background={metrics[metric].color}></span>
    <span class="value" class:before={left > 60} style:left="{left}%">{formatPercent(growth(marked) - 1, 0, 'exceptZero')}</span>
{/if}

<style>
    svg {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        overflow: visible;
    }
    line,
    path {
        fill: none;
        vector-effect: non-scaling-stroke;
    }
    path {
        stroke-width: 1.75px;
        stroke-linejoin: round;
    }
    .mark {
        stroke: var(--color-rule);
    }
    .hovered {
        stroke: var(--color-muted);
    }
    .dot {
        position: absolute;
        width: 8px;
        height: 8px;
        margin: -4px;
        border-radius: 50%;
        pointer-events: none;
    }
    .value {
        position: absolute;
        top: var(--space-2xs);
        margin-left: var(--space-xs);
        font-size: var(--text-xs);
        font-variant-numeric: tabular-nums;
        line-height: 1.3;
        pointer-events: none;
    }
    .value.before {
        margin-left: calc(-1 * var(--space-xs));
        transform: translateX(-100%);
    }
</style>

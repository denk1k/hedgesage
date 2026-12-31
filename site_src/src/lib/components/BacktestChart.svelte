<script lang="ts">
    import { scaleLog, scaleUtc } from 'd3-scale';
    import { line } from 'd3-shape';
    import { markAmounts, markDate, nearest } from '$lib/chart';
    import { formatDate, formatMoney, type Point } from '$lib/data';
    import { metricKeys, metrics, type Metric } from '$lib/metrics';

    let { points, selected, tall = false }: { points: Point[]; selected: Metric; tall?: boolean } = $props();

    let width = $state(1000);
    const left = 52;
    const right = 6;
    const height = $derived(tall && width > 640 ? 400 : 300);
    const bottom = $derived(height - 28);

    const days = $derived([points[0].date, points[points.length - 1].date]);
    const values = $derived(points.flatMap((point) => metricKeys.map((metric) => point[`PortfolioValue_${metric}`])).filter((v) => v !== null));
    const lowest = $derived(Math.min(...values));
    const highest = $derived(Math.max(...values));

    const x = $derived(scaleUtc(days, [left, width - right]));
    // Logarithmic, like the lines in the table: the same height is always the same change in percent.
    const y = $derived(scaleLog([lowest, highest], [bottom - 8, 8]));

    // The selected strategy is drawn last, on top of the others.
    const lines = $derived(
        [...metricKeys.filter((metric) => metric !== selected), selected].map((metric) => {
            const key = `PortfolioValue_${metric}`;
            return {
                metric,
                key,
                d: line<Point>(
                    (point) => x(point.date),
                    (point) => y(point[key])
                ).defined((point) => point[key] !== null)(points)
            };
        })
    );

    let hovered = $state.raw<Point | null>(null);
    // When a fund stops filing, its own portfolio ends before the copied ones. The last day on which all three exist is shown then.
    const last = $derived(points.findLast((point) => lines.every(({ key }) => point[key] !== null)) ?? points[points.length - 1]);
    const shown = $derived(hovered ?? last);

    function follow(event: PointerEvent) {
        const box = (event.currentTarget as SVGElement).getBoundingClientRect();
        hovered = nearest(points, x.invert(((event.clientX - box.left) / box.width) * width));
    }
</script>

<div class="readout">
    {#each metricKeys as metric}
        {@const value = shown[`PortfolioValue_${metric}`]}
        <span class:muted={metric !== selected}>
            <span class="key" style:background={metrics[metric].color}></span>
            {metrics[metric].label}
            <b>{value === null ? 'N/A' : formatMoney(value)}</b>
        </span>
    {/each}
    <time class="muted" datetime={shown.date.toISOString().slice(0, 10)}>{formatDate(shown.date)}</time>
</div>

<div bind:clientWidth={width}>
    <svg
        class="chart"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-label="Growth of {formatMoney(1e6)} from {formatDate(days[0])} to {formatDate(days[1])}, on a logarithmic scale"
        onpointermove={follow}
        onpointerleave={() => (hovered = null)}
    >
        {#each markAmounts(lowest, highest) as mark}
            <line x1={left} x2={width - right} y1={y(mark)} y2={y(mark)} />
            <text x={left - 8} y={y(mark)} dy="0.32em" text-anchor="end">{formatMoney(mark)}</text>
        {/each}
        {#each x.ticks(width < 640 ? 4 : 8) as mark}
            <text x={x(mark)} y={height - 6} text-anchor="middle">{markDate(mark, days)}</text>
        {/each}
        {#each lines as { metric, d }}
            <path {d} class:selected={metric === selected} style:stroke={metrics[metric].color} />
        {/each}
        {#if hovered}
            <line class="hovered" x1={x(hovered.date)} x2={x(hovered.date)} y1="0" y2={bottom} />
            {#each lines as { metric, key }}
                {#if hovered[key] !== null}
                    <circle cx={x(hovered.date)} cy={y(hovered[key])} r="4.5" style:fill={metrics[metric].color} />
                {/if}
            {/each}
        {/if}
    </svg>
</div>

<style>
    path {
        stroke-width: 1.25px;
    }
    path.selected {
        stroke-width: 2.25px;
    }
</style>

<script lang="ts">
    import { scaleLog, scaleUtc } from 'd3-scale';
    import { line } from 'd3-shape';
    import { markAmounts, markDate, nearest } from '$lib/chart';
    import { formatDate, formatMoney, type Point } from '$lib/data';
    import { metricKeys, metrics, type Metric } from '$lib/metrics';

    let { points, selected, tall = false }: { points: Point[]; selected: Metric; tall?: boolean } = $props();

    // In the order of the readout.
    const strategies = metricKeys.map((metric) => ({ key: `PortfolioValue_${metric}`, ...metrics[metric] }));
    const index = { key: 'index', label: 'S&P 500 with dividends', color: 'var(--series-benchmark)' };

    let width = $state(1000);
    const left = 52;
    const right = 6;
    const height = $derived(tall && width > 640 ? 400 : 300);
    const bottom = $derived(height - 28);

    // The index starts with the selected strategy: on the same day, with the same amount.
    const selectedKey = $derived(`PortfolioValue_${selected}`);
    const days = $derived.by(() => {
        const isComparable = (point: Point) => point[selectedKey] !== null && point.index !== null;
        const start = points.find(isComparable);
        const invested = (point: Point) => (point.index / start!.index) * start![selectedKey];
        return points.map((point): Point => ({ ...point, index: isComparable(point) ? invested(point) : null }));
    });
    const period = $derived([days[0].date, days[days.length - 1].date]);
    const values = $derived(days.flatMap((day) => [...strategies, index].map(({ key }) => day[key])).filter((v) => v !== null));
    const lowest = $derived(Math.min(...values));
    const highest = $derived(Math.max(...values));

    const x = $derived(scaleUtc(period, [left, width - right]));
    // Logarithmic, like the lines in the table: the same height is always the same change in percent.
    const y = $derived(scaleLog([lowest, highest], [bottom - 8, 8]));

    // The selected strategy is drawn last, on top of the others.
    const lines = $derived(
        [index, ...strategies.filter(({ key }) => key !== selectedKey), ...strategies.filter(({ key }) => key === selectedKey)].map(
            ({ key, color }) => ({
                key,
                color,
                d: line<Point>(
                    (day) => x(day.date),
                    (day) => y(day[key])
                ).defined((day) => day[key] !== null)(days)
            })
        )
    );

    let pointer = $state.raw<Date | null>(null);
    const hovered = $derived(pointer && nearest(days, pointer));
    // When a fund stops filing, its own portfolio ends before the copied ones. The last day on which all three exist is shown then.
    const last = $derived(days.findLast((day) => strategies.every(({ key }) => day[key] !== null)) ?? days[days.length - 1]);
    const shown = $derived(hovered ?? last);

    function follow(event: PointerEvent) {
        const box = (event.currentTarget as SVGElement).getBoundingClientRect();
        pointer = x.invert(((event.clientX - box.left) / box.width) * width);
    }
</script>

<div class="readout">
    {#each [...strategies, index] as { key, label, color }}
        <span class:muted={key !== selectedKey && key !== index.key}>
            <span class="key" style:background={color}></span>
            {label}
            <b>{shown[key] === null ? 'N/A' : formatMoney(shown[key])}</b>
        </span>
    {/each}
    <time class="muted" datetime={shown.date.toISOString().slice(0, 10)}>{formatDate(shown.date)}</time>
</div>

<div bind:clientWidth={width}>
    <svg
        class="chart"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-label="Value of the three strategies and of the same money in the S&P 500 from {formatDate(period[0])} to {formatDate(period[1])}, on a logarithmic scale"
        onpointermove={follow}
        onpointerleave={() => (pointer = null)}
    >
        {#each markAmounts(lowest, highest) as mark}
            <line x1={left} x2={width - right} y1={y(mark)} y2={y(mark)} />
            <text x={left - 8} y={y(mark)} dy="0.32em" text-anchor="end">{formatMoney(mark)}</text>
        {/each}
        {#each x.ticks(width < 640 ? 4 : 8) as mark}
            <text x={x(mark)} y={height - 6} text-anchor="middle">{markDate(mark, period)}</text>
        {/each}
        {#each lines as { key, color, d }}
            <path {d} class:selected={key === selectedKey} style:stroke={color} />
        {/each}
        {#if hovered}
            <line class="hovered" x1={x(hovered.date)} x2={x(hovered.date)} y1="0" y2={bottom} />
            {#each lines as { key, color }}
                {#if hovered[key] !== null}
                    <circle cx={x(hovered.date)} cy={y(hovered[key])} r="4.5" style:fill={color} />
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

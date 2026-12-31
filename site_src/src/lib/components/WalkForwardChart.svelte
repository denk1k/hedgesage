<script lang="ts">
    import { scaleLinear, scaleLog, scaleUtc } from 'd3-scale';
    import { line } from 'd3-shape';
    import { markAmounts, markDate, nearest } from '$lib/chart';
    import { formatDate, formatMoney, type Point } from '$lib/data';

    type Quarter = { date: string; end_date: string; value_start: number; value_end: number; benchmark_return: number };
    type Props = { points: Point[]; quarters: Quarter[]; selected: number; onselect: (quarter: number) => void };
    let { points, quarters, selected, onselect }: Props = $props();

    // In the order they are drawn: the portfolio lies on top of the index.
    const lines = [
        { key: 'SP500_total_return', label: 'S&P 500 with dividends', color: 'var(--series-benchmark)' },
        { key: 'PortfolioValue_etf', label: 'Walk-forward portfolio', color: 'var(--series-copy)' }
    ];

    // Two plots on one time axis: growth on top, the lead over the index in each quarter below.
    let width = $state(1000);
    const left = 52;
    const right = 6;
    const growthHeight = $derived(width < 640 ? 220 : 320);
    const leadTop = $derived(growthHeight + 48);
    const leadBottom = $derived(leadTop + 96);
    const height = $derived(leadBottom + 26);

    const days = $derived([points[0].date, points[points.length - 1].date]);
    const x = $derived(scaleUtc(days, [left, width - right]));
    const values = $derived(points.flatMap((point) => lines.map(({ key }) => point[key] as number)));
    const lowest = $derived(Math.min(...values));
    const highest = $derived(Math.max(...values));
    // Logarithmic, like every growth chart on the site: the same height is always the same change in percent.
    const y = $derived(scaleLog([lowest, highest], [growthHeight, 8]));

    const leads = $derived(quarters.map((q) => (q.value_end / q.value_start - 1 - q.benchmark_return) * 100));
    const furthest = $derived(Math.max(1, ...leads.map(Math.abs)));
    const yLead = $derived(scaleLinear([-furthest, furthest], [leadBottom, leadTop]));
    const bands = $derived(quarters.map((q) => ({ start: x(new Date(q.date)), end: x(new Date(q.end_date)) })));

    let hovered = $state.raw<Point | null>(null);
    const shown = $derived(hovered ?? points[points.length - 1]);
    const hoveredQuarter = $derived(hovered && quarterOf(hovered));

    function quarterOf({ date }: Point) {
        const day = date.toISOString().slice(0, 10);
        return Math.max(0, quarters.findLastIndex((q) => q.date <= day));
    }

    function pointAt(event: MouseEvent) {
        const box = (event.currentTarget as SVGElement).getBoundingClientRect();
        return nearest(points, x.invert(((event.clientX - box.left) / box.width) * width));
    }
</script>

<div class="readout">
    {#each [...lines].reverse() as { key, label, color }}
        <span>
            <span class="key" style:background={color}></span>
            {label} <b>{formatMoney(shown[key])}</b>
        </span>
    {/each}
    <time class="muted" datetime={shown.date.toISOString().slice(0, 10)}>{formatDate(shown.date)}</time>
</div>

<div bind:clientWidth={width}>
    <!-- The buttons, the list of quarters and the table on the page do the same without a mouse. -->
    <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
    <svg
        class="chart"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-label="Growth of {formatMoney(points[0].PortfolioValue_etf)} since {formatDate(days[0])} on a logarithmic scale, and the lead over the S&P 500 in each quarter"
        onpointermove={(event) => (hovered = pointAt(event))}
        onpointerleave={() => (hovered = null)}
        onclick={(event) => onselect(quarterOf(pointAt(event)))}
    >
        {#each bands as { start, end }, i}
            {#if i === selected || i === hoveredQuarter}
                <rect class="quarter" class:selected={i === selected} x={start} width={Math.max(2, end - start)} height={leadBottom} />
            {/if}
        {/each}

        {#each markAmounts(lowest, highest) as mark}
            <line x1={left} x2={width - right} y1={y(mark)} y2={y(mark)} />
            <text x={left - 8} y={y(mark)} dy="0.32em" text-anchor="end">{formatMoney(mark)}</text>
        {/each}
        {#each lines as { key, color }}
            <path
                d={line<Point>(
                    (point) => x(point.date),
                    (point) => y(point[key])
                )(points)}
                style:stroke={color}
            />
        {/each}

        <text x={left} y={leadTop - 14}>
            {width < 640 ? 'Lead over the S&P 500, in points' : 'Lead over the S&P 500 in each quarter, in percentage points'}
        </text>
        {#each yLead.ticks(3) as mark}
            <line x1={left} x2={width - right} y1={yLead(mark)} y2={yLead(mark)} />
            <text x={left - 8} y={yLead(mark)} dy="0.32em" text-anchor="end">{mark > 0 ? '+' : ''}{String(mark).replace('-', '−')}</text>
        {/each}
        {#each bands as { start, end }, i}
            {@const barWidth = Math.max(2, Math.min(24, end - start - 2))}
            <rect
                class="lead"
                class:behind={leads[i] < 0}
                x={(start + end - barWidth) / 2}
                y={Math.min(yLead(0), yLead(leads[i]))}
                width={barWidth}
                height={Math.abs(yLead(leads[i]) - yLead(0))}
                rx="2"
            />
        {/each}

        {#each x.ticks(width < 640 ? 4 : 8) as mark}
            <text x={x(mark)} y={height - 6} text-anchor="middle">{markDate(mark, days)}</text>
        {/each}

        {#if hovered}
            <line class="hovered" x1={x(hovered.date)} x2={x(hovered.date)} y1="0" y2={leadBottom} />
            {#each lines as { key, color }}
                <circle cx={x(hovered.date)} cy={y(hovered[key])} r="5" style:fill={color} />
            {/each}
        {/if}
    </svg>
</div>

<style>
    svg {
        cursor: pointer;
    }
    .quarter {
        fill: var(--color-paper-2);
        opacity: 0.6;
    }
    .quarter.selected {
        opacity: 1;
    }
    .lead {
        fill: var(--series-copy);
    }
    .lead.behind {
        fill: var(--color-edge);
    }
</style>

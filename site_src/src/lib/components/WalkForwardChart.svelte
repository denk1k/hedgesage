<script lang="ts">
    import { scaleLinear, scaleUtc } from "d3-scale";
    import { line } from "d3-shape";
    import { formatDate, formatMoney, type Point } from "$lib/data";

    type Quarter = {
        date: string;
        end_date: string;
        value_start: number;
        value_end: number;
        benchmark_return: number;
    };
    let {
        points,
        quarters,
        selected,
        onselect,
    }: { points: Point[]; quarters: Quarter[]; selected: number; onselect: (quarter: number) => void } = $props();

    const lines = [
        { key: "SP500_total_return", label: "S&P 500 with dividends", color: "var(--series-benchmark)" },
        { key: "PortfolioValue_etf", label: "Walk-forward portfolio", color: "var(--series-copy)" },
    ];

    // Two plots on one time axis: growth on top, the lead over the index per quarter below.
    let width = $state(1000);
    const left = 52;
    const right = 6;
    const growthHeight = $derived(width < 640 ? 220 : 320);
    const leadTop = $derived(growthHeight + 48);
    const leadHeight = 96;
    const height = $derived(leadTop + leadHeight + 26);

    const x = $derived(scaleUtc([points[0].date, points[points.length - 1].date], [left, width - right]));
    const values = $derived(points.flatMap((p) => lines.map((l) => p[l.key] as number)));
    const y = $derived(scaleLinear([Math.min(...values), Math.max(...values)], [growthHeight, 8]).nice(4));
    const leads = $derived(quarters.map((q) => (q.value_end / q.value_start - 1 - q.benchmark_return) * 100));
    const furthest = $derived(Math.max(1, ...leads.map(Math.abs)));
    const yLead = $derived(scaleLinear([-furthest, furthest], [leadTop + leadHeight, leadTop]));

    const paths = $derived(
        lines.map((l) => ({
            ...l,
            d: line<Point>((p) => x(p.date), (p) => y(p[l.key]))(points),
        }))
    );
    const bands = $derived(
        quarters.map((q) => ({ start: x(new Date(q.date)), end: x(new Date(q.end_date)) }))
    );

    let hovered = $state<number | null>(null);
    const shown = $derived(points[Math.min(hovered ?? points.length - 1, points.length - 1)]);
    const hoveredQuarter = $derived(hovered === null ? null : quarterAt(points[hovered].date));

    function quarterAt(date: Date) {
        const day = date.toISOString().slice(0, 10);
        return Math.max(0, quarters.findLastIndex((q) => q.date <= day));
    }

    function pointAt(event: PointerEvent | MouseEvent) {
        const box = (event.currentTarget as SVGElement).getBoundingClientRect();
        const time = x.invert(((event.clientX - box.left) / box.width) * width).getTime();
        const after = points.findIndex((p) => p.date.getTime() >= time);
        if (after === -1) return points.length - 1;
        if (after === 0) return 0;
        const [a, b] = [points[after - 1], points[after]].map((p) => Math.abs(p.date.getTime() - time));
        return a < b ? after - 1 : after;
    }
</script>

<div class="space-y-3">
    <div class="flex flex-wrap items-center gap-x-6 gap-y-1 text-sm">
        {#each [...lines].reverse() as { key, label, color }}
            <span class="inline-flex items-center gap-2">
                <span class="h-0.5 w-4 rounded-full" style:background={color}></span>
                <span class="text-muted-foreground">{label}</span>
                <span class="font-semibold tabular-nums">{formatMoney(shown[key])}</span>
            </span>
        {/each}
        <span class="text-muted-foreground tabular-nums sm:ml-auto">{formatDate(shown.date)}</span>
    </div>

    <div bind:clientWidth={width}>
        <!-- The buttons, the list of quarters and the table on the page do the same without a mouse. -->
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
        <svg
            viewBox="0 0 {width} {height}"
            class="block w-full cursor-pointer touch-pan-y select-none text-xs"
            role="img"
            aria-label="Growth of {formatMoney(points[0].PortfolioValue_etf)} since {formatDate(points[0].date)}, and the lead over the S&P 500 in each quarter"
            onpointermove={(e) => (hovered = pointAt(e))}
            onpointerleave={() => (hovered = null)}
            onclick={(e) => onselect(quarterAt(points[pointAt(e)].date))}
        >
            {#each bands as band, i}
                {#if i === selected || i === hoveredQuarter}
                    <rect
                        x={band.start}
                        y="0"
                        width={Math.max(2, band.end - band.start)}
                        height={leadTop + leadHeight}
                        class="fill-foreground"
                        opacity={i === selected ? 0.1 : 0.05}
                    />
                {/if}
            {/each}

            {#each y.ticks(4) as tick}
                <line x1={left} x2={width - right} y1={y(tick)} y2={y(tick)} class="stroke-border" />
                <text x={left - 8} y={y(tick)} dy="0.32em" text-anchor="end" class="fill-muted-foreground tabular-nums">
                    {formatMoney(tick)}
                </text>
            {/each}
            {#each paths as { d, color }}
                <path {d} fill="none" stroke={color} stroke-width="2" stroke-linejoin="round" stroke-linecap="round" />
            {/each}

            <text x={left} y={leadTop - 14} class="fill-muted-foreground">
                {width < 640 ? "Lead over the S&P 500, in points" : "Lead over the S&P 500 in each quarter, in percentage points"}
            </text>
            {#each yLead.ticks(3) as tick}
                <line x1={left} x2={width - right} y1={yLead(tick)} y2={yLead(tick)} class="stroke-border" />
                <text x={left - 8} y={yLead(tick)} dy="0.32em" text-anchor="end" class="fill-muted-foreground tabular-nums">
                    {tick > 0 ? "+" : ""}{tick}
                </text>
            {/each}
            {#each bands as band, i}
                {@const barWidth = Math.max(2, Math.min(24, band.end - band.start - 2))}
                <rect
                    x={(band.start + band.end - barWidth) / 2}
                    y={Math.min(yLead(0), yLead(leads[i]))}
                    width={barWidth}
                    height={Math.abs(yLead(leads[i]) - yLead(0))}
                    rx="2"
                    fill={leads[i] >= 0 ? "var(--series-copy)" : "var(--series-behind)"}
                />
            {/each}

            {#each x.ticks(width < 640 ? 4 : 8) as tick}
                <text x={x(tick)} y={height - 6} text-anchor="middle" class="fill-muted-foreground tabular-nums">
                    {formatDate(tick, tick.getUTCMonth() ? { month: "short", year: "numeric" } : { year: "numeric" })}
                </text>
            {/each}

            {#if hovered !== null}
                <line x1={x(shown.date)} x2={x(shown.date)} y1="0" y2={leadTop + leadHeight} class="stroke-muted-foreground" />
                {#each lines as { key, color }}
                    <circle cx={x(shown.date)} cy={y(shown[key])} r="5" fill={color} stroke="var(--card)" stroke-width="2" />
                {/each}
            {/if}
        </svg>
    </div>
</div>

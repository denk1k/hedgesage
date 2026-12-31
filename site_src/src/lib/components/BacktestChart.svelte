<script lang="ts">
    import * as Chart from "$lib/components/ui/chart/index.js";
    import { LineChart } from "layerchart";
    import { scaleUtc } from "d3-scale";
    import { formatDate, formatMoney, type Point } from "$lib/data";
    import { chartConfig, metrics, type Metric } from "$lib/metrics";

    let {
        data,
        shown,
        axisDate = { month: "short", year: "numeric" },
        class: className = "aspect-auto h-full w-full",
    }: { data: Point[]; shown: Metric[]; axisDate?: Intl.DateTimeFormatOptions; class?: string } = $props();
</script>

<Chart.Container config={chartConfig} class={className}>
    <LineChart
        {data}
        x="date"
        xScale={scaleUtc()}
        padding={{ top: 8, right: 8, bottom: 24, left: 44 }}
        series={shown.map((metric) => ({ key: `PortfolioValue_${metric}`, ...metrics[metric] }))}
        props={{
            spline: { motion: "tween", strokeWidth: 2 },
            yAxis: { format: formatMoney },
            xAxis: { tickSpacing: 120, format: (date) => formatDate(date, axisDate) },
            highlight: { points: { r: 4 } },
        }}
    >
        {#snippet tooltip()}
            <Chart.Tooltip class="w-max" labelFormatter={(date: Date) => formatDate(date)}>
                {#snippet formatter({ name, value, item })}
                    <span class="size-2.5 shrink-0 rounded-[2px]" style:background={item.color}></span>
                    <span class="text-muted-foreground">{name}</span>
                    <span class="ml-auto font-medium tabular-nums">{formatMoney(value as number)}</span>
                {/snippet}
            </Chart.Tooltip>
        {/snippet}
    </LineChart>
</Chart.Container>

<script lang="ts">
    import * as Card from "$lib/components/ui/card/index.js";
    import * as Select from "$lib/components/ui/select/index.js";
    import * as Alert from "$lib/components/ui/alert/index.js";
    import * as Drawer from "$lib/components/ui/drawer/index.js";
    import * as Tooltip from "$lib/components/ui/tooltip/index";
    import { Button, buttonVariants } from "$lib/components/ui/button";
    import { base } from '$app/paths';
    import Expand from "@lucide/svelte/icons/expand";
    import BacktestChart from "$lib/components/BacktestChart.svelte";
    import AllocationsDataTable from "$lib/components/AllocationsDataTable.svelte";
    import { Skeleton } from "$lib/components/ui/skeleton/index.js";
    import { onMount, onDestroy } from "svelte";
    import { cn } from "$lib/utils";
    import { loadBacktest, loadHoldings, type Holding } from "$lib/data";
    import { metrics, type Metric } from "$lib/metrics";

    export let cik: string;
    export let fundData: any;
    export let meta: any = null;
    let chartVisible = false;
    let cardRef: HTMLElement;

    export let metricType: Metric = "copy";
    let activeMetric: Metric = metricType; // Local state for interaction

    // Sync local state when prop changes (from global filter)
    $: if (metricType) {
        activeMetric = metricType;
    }

    let chartData: any[] | null = null;
    let isLoading = false;
    let error: string | null = null;
    let drawerOpen = false;
    let allocationsDrawerOpen = false;
    let allocationsData: Holding[] | null = null;
    let isAllocationsLoading = false;
    let allocationsError: string | null = null;

    $: selectedMetrics = fundData.backtest_results
        ? {
              earliest_filing_date: fundData.earliest_filing_date || null,
              total_return:
                  fundData.backtest_results[
                      `total_return${metrics[activeMetric].suffix}`
                  ] ?? null,
              annualized_return:
                  fundData.backtest_results[
                      `annualized_return${metrics[activeMetric].suffix}`
                  ] ?? null,
              sharpe_ratio:
                  fundData.backtest_results[
                      `sharpe_ratio${metrics[activeMetric].suffix}`
                  ] ?? null,
              max_drawdown:
                  fundData.backtest_results[
                      `max_drawdown${metrics[activeMetric].suffix}`
                  ] ?? null,
              calmar_ratio:
                  fundData.backtest_results[
                      `calmar_ratio${metrics[activeMetric].suffix}`
                  ] ?? null,
          }
        : null;

    let observer: IntersectionObserver;

    onMount(() => {
        observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    chartVisible = entry.isIntersecting;
                });
            },
            {
                rootMargin: "0px",
                threshold: 0.1, // when 10% of the card is visible
            },
        );

        if (cardRef) {
            observer.observe(cardRef);
        }
    });
    onDestroy(() => {
        if (observer && cardRef) {
            observer.unobserve(cardRef);
        }
    });

    let debounceTimer: ReturnType<typeof setTimeout>;

    $: if (chartVisible && !chartData && !isLoading && !error) {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            if (chartVisible) loadChartData();
        }, 300);
    } else if (!chartVisible) {
        clearTimeout(debounceTimer);
        if (chartData) {
            chartData = null;
        }
        if (abortController) {
            abortController.abort();
            abortController = null;
        }
    }

    let abortController: AbortController | null = null;

    async function loadChartData() {
        if (abortController) {
            abortController.abort();
        }
        abortController = new AbortController();
        const signal = abortController.signal;

        isLoading = true;
        error = null;
        try {
            const parsedData = await loadBacktest(cik, signal);
            if (chartVisible) {
                chartData = parsedData;
            }
        } catch (e: any) {
            if (e.name !== 'AbortError') {
                error = e.message;
            }
        } finally {
            isLoading = false;
            abortController = null;
        }
    }

    async function loadAllocationsData() {
        isAllocationsLoading = true;
        allocationsError = null;
        try {
            allocationsData = await loadHoldings(cik);
        } catch (e: any) {
            allocationsError = e.message;
        } finally {
            isAllocationsLoading = false;
        }
    }


    $: if (
        allocationsDrawerOpen &&
        !allocationsData &&
        !isAllocationsLoading &&
        !allocationsError
    ) {
        loadAllocationsData();
    }
    
    // Formatters
    function formatPercent(val: any) {
        if (val === undefined || val === null) return "N/A";
        return `${(val * 100).toFixed(2)}%`;
    }

    function formatNumber(val: any) {
        if (val === undefined || val === null) return "N/A";
        return val.toFixed(2);
    }
</script>

<div bind:this={cardRef}>
    <Card.Root>
        <Card.Header>
             <div class="flex justify-between items-start gap-4">
                <div class="min-w-0 wrap-anywhere">
                   <Card.Title>
                        <a href="{base}/funds/{cik}" class="hover:underline transition-all">{fundData.name}</a>
                    </Card.Title>
                </div>
                <span class="shrink-0 text-xs text-muted-foreground/60 font-mono">CIK: {cik}</span>
            </div>
            
        </Card.Header>
        <Card.Content>
            <div class="space-y-4">
                {#if selectedMetrics}
                     <!-- Selector & Total Return -->
                    <div class="flex justify-between items-center bg-muted/30 p-1 rounded-lg">
                        <div class="flex flex-wrap gap-1">
                            <Tooltip.Provider delayDuration={0}>
                                {#each Object.entries(metrics) as [key, m]}
                                    <Tooltip.Root>
                                        <Tooltip.Trigger 
                                            class={buttonVariants({ 
                                                variant: activeMetric === key ? "secondary" : "ghost", 
                                                size: "sm", 
                                                className: "h-7 text-xs px-2" 
                                            })}
                                            onclick={() => activeMetric = key as Metric}
                                        >
                                            {m.label}
                                        </Tooltip.Trigger>
                                        <Tooltip.Content>
                                            <p class="max-w-xs">{m.tooltip}</p>
                                        </Tooltip.Content>
                                    </Tooltip.Root>
                                {/each}
                            </Tooltip.Provider>
                        </div>
                        
                        <!-- Total Return Badge -->
                        <div class={cn(
                            "h-7 px-2 flex items-center justify-center text-xs font-medium rounded-md border ml-2",
                            (selectedMetrics.total_return || 0) >= 0 ? "bg-green-500/10 text-green-600 border-green-200 dark:bg-green-500/20 dark:text-green-400 dark:border-green-800" : "bg-red-500/10 text-red-600 border-red-200 dark:bg-red-500/20 dark:text-red-400 dark:border-red-800"
                        )}>
                             {(selectedMetrics.total_return || 0) >= 0 ? "+":""}{((selectedMetrics.total_return || 0) * 100).toFixed(0)}%
                        </div>
                    </div>

                    <!-- Statistics Grid -->
                    <div class="grid grid-cols-3 gap-2">
                         <!-- Annualized Return -->
                        <div class={cn(
                            "rounded-md border p-2 flex flex-col items-center justify-center text-center",
                            (selectedMetrics.annualized_return || 0) >= 0 ? "bg-green-500/10 border-green-200 dark:border-green-800" : "bg-red-500/10 border-red-200 dark:border-red-800"
                        )}>
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Annualized</span>
                            <span class={cn("font-bold text-sm", (selectedMetrics.annualized_return || 0) >= 0 ? "text-green-600 dark:text-green-400" : "text-red-600 dark:text-red-400")}>
                                {formatPercent(selectedMetrics.annualized_return)}
                            </span>
                        </div>

                        <!-- Sharpe -->
                        <div class="rounded-md border p-2 flex flex-col items-center justify-center text-center bg-card">
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Sharpe</span>
                            <span class="font-bold text-sm">{formatNumber(selectedMetrics.sharpe_ratio)}</span>
                        </div>
                        
                         <!-- Calmar -->
                        <div class="rounded-md border p-2 flex flex-col items-center justify-center text-center bg-card">
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Calmar</span>
                            <span class="font-bold text-sm">{formatNumber(selectedMetrics.calmar_ratio)}</span>
                        </div>

                        <!-- Max Drawdown -->
                        <div class="rounded-md border p-2 flex flex-col items-center justify-center text-center bg-card">
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Max Drawdown</span>
                            <span class="font-bold text-sm text-red-600 dark:text-red-400">{formatPercent(selectedMetrics.max_drawdown)}</span>
                        </div>

                        <!-- Active Allocations -->
                         <div class="rounded-md border p-2 flex flex-col items-center justify-center text-center bg-card">
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Allocations</span>
                            <span class="font-bold text-sm whitespace-nowrap">{meta?.practical_update_date || "N/A"}</span>
                        </div>

                         <!-- Earliest Filing -->
                         <div class="rounded-md border p-2 flex flex-col items-center justify-center text-center bg-card">
                            <span class="text-[9px] text-muted-foreground uppercase tracking-wider">Earliest Filing</span>
                            <span class="font-bold text-sm whitespace-nowrap">{selectedMetrics.earliest_filing_date || "N/A"}</span>
                        </div>
                    </div>
                {/if}
                <div
                    class="relative h-[250px] flex items-center justify-center rounded-md border"
                >
                    {#if chartVisible}
                        {#if isLoading}
                            <div class="flex w-full h-full items-end gap-2 p-4">
                                <Skeleton class="h-1/3 w-full" />
                                <Skeleton class="h-2/3 w-full" />
                                <Skeleton class="h-1/2 w-full" />
                                <Skeleton class="h-3/4 w-full" />
                                <Skeleton class="h-full w-full" />
                                <Skeleton class="h-1/2 w-full" />
                            </div>
                        {:else if error}
                            <div class="flex flex-col items-center gap-4">
                                <Alert.Root variant="destructive">
                                    <Alert.Title>Error</Alert.Title>
                                    <Alert.Description
                                        >{error}</Alert.Description
                                    >
                                </Alert.Root>
                                <Button onclick={loadChartData}>Retry</Button>
                            </div>
                        {:else if chartData}
                            <Button
                                variant="ghost"
                                size="icon"
                                class="absolute top-1 right-1 z-10 h-8 w-8"
                                onclick={() => (drawerOpen = true)}
                            >
                                <Expand class="h-3 w-3" />
                            </Button>
                            {#key activeMetric}
                                <BacktestChart data={chartData} shown={[activeMetric]} />
                            {/key}
                        {/if}
                    {:else}
                        <div class="text-center">
                            <p class="text-sm text-muted-foreground">
                                Scroll to load chart
                            </p>
                        </div>
                    {/if}
                </div>
                <Button onclick={() => (allocationsDrawerOpen = true)}
                    class="w-full" variant="outline">View Allocations</Button
                >
            </div>
        </Card.Content>
    </Card.Root>
</div>

<Drawer.Root bind:open={drawerOpen}>
    <Drawer.Content>
        {#if drawerOpen}
        <Drawer.Header>
            <Drawer.Title
                >{fundData.name} - Performance Chart</Drawer.Title
            >
        </Drawer.Header>
        <div class="flex h-[90vh] min-h-0 flex-col gap-3 px-4 pb-4">
            <div class="flex flex-wrap gap-x-6 gap-y-1 text-sm text-muted-foreground">
                {#each Object.values(metrics) as { label, color }}
                    <span class="inline-flex items-center gap-2">
                        <span class="h-0.5 w-4 rounded-full" style:background={color}></span>
                        {label}
                    </span>
                {/each}
            </div>
            <div class="min-h-0 flex-1">
                {#if chartData}
                    <BacktestChart data={chartData} shown={["copy", "copy_scaled", "fund"]} />
                {/if}
            </div>
        </div>
        {/if}
    </Drawer.Content>
</Drawer.Root>

<Drawer.Root bind:open={allocationsDrawerOpen}>
    <Drawer.Content>
        {#if allocationsDrawerOpen}
        <div class="p-4">
            <Drawer.Header>
                <Drawer.Title>{fundData.name} - Allocations</Drawer.Title>
                <Drawer.Description>
                    This page shows the current allocations for the hedge fund.<br />
                    Last updated: {meta?.technical_update_date || "N/A"}<br />
                    Last change in allocations: {meta?.practical_update_date || "N/A"}
                </Drawer.Description>
            </Drawer.Header>
            <div class="h-[90vh] overflow-auto">
                {#if isAllocationsLoading}
                    <p>Loading allocations...</p>
                {:else if allocationsError}
                    <div class="text-red-500">{allocationsError}</div>
                    <Button onclick={loadAllocationsData}>Retry</Button>
                {:else if allocationsData}
                    <AllocationsDataTable data={allocationsData} />
                {/if}
            </div>
        </div>
        {/if}
    </Drawer.Content>
</Drawer.Root>

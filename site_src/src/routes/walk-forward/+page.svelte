<script lang="ts">
    import { onMount } from "svelte";
    import { base } from "$app/paths";
    import { browser } from "$app/environment";
    import { goto } from "$app/navigation";
    import { page } from "$app/state";
    import Header from "$lib/components/Header.svelte";
    import WalkForwardChart from "$lib/components/WalkForwardChart.svelte";
    import * as Card from "$lib/components/ui/card/index.js";
    import * as Select from "$lib/components/ui/select/index.js";
    import * as Table from "$lib/components/ui/table/index.js";
    import { Button } from "$lib/components/ui/button/index.js";
    import ChevronLeft from "@lucide/svelte/icons/chevron-left";
    import ChevronRight from "@lucide/svelte/icons/chevron-right";
    import { formatDate, formatMoney, formatPercent, loadJson, loadText, parseSeries } from "$lib/data";

    let { data } = $props();

    let result = $state.raw({ meta: data.meta, points: parseSeries(data.values) });
    const meta = $derived(result.meta);
    const quarters = $derived(meta.windows);

    onMount(async () => {
        try {
            const [meta, values] = await Promise.all([
                loadJson("sec/pit_etf_meta.json"),
                loadText("sec/pit_etf_backtest_values.csv"),
            ]);
            if (meta.end_date > result.meta.end_date) result = { meta, points: parseSeries(values) };
        } catch {
            // Offline or GitHub is down: the page keeps the numbers it was built with, and shows their date.
        }
    });

    // The quarter is part of the address, so a view can be shared.
    const selected = $derived.by(() => {
        const wanted = browser && page.url.searchParams.get("quarter");
        const found = quarters.findIndex((q: any) => q.date === wanted);
        return found === -1 ? quarters.length - 1 : found;
    });
    const quarter = $derived(quarters[selected]);

    function select(i: number) {
        goto(`?quarter=${quarters[i].date}`, { replaceState: true, noScroll: true, keepFocus: true });
    }

    const change = (value: number) => formatPercent(value, 1, "exceptZero");
    const portfolioReturn = (q: any) => q.value_end / q.value_start - 1;
    const period = (q: any) => `${formatDate(q.date)} to ${formatDate(q.end_date)}`;

    const comparison = $derived(
        [
            ["Total return", "total_return", change],
            ["Return per year", "annualized_return", change],
            ["Sharpe ratio", "sharpe_ratio", (v: number) => v.toFixed(2)],
            ["Deepest fall", "max_drawdown", change],
        ].map(([label, key, format]: any) => ({
            label,
            portfolio: format(meta.backtest_results[key]),
            index: format(meta.benchmark_results[key]),
        }))
    );
    const filter = $derived(meta.config.filter);
    const gainColor = (value: number) => (value >= 0 ? "text-green-600 dark:text-green-400" : "text-red-600 dark:text-red-400");
</script>

<svelte:head>
    <title>Walk-forward test | HedgeSage</title>
</svelte:head>

<Header />

<main class="container mx-auto space-y-8 p-4 pb-16">
    <section class="grid items-end gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,28rem)] lg:gap-12">
        <div class="max-w-prose space-y-3">
            <h1 class="text-2xl font-bold">Walk-forward test</h1>
            <p class="text-muted-foreground">
                What if you had picked funds with this site's filter all along? Every quarter, this portfolio copies the
                {meta.config.top_n_funds} funds that ranked best that day, judged only by what was public at the time.
            </p>
            <p>
                Since {formatDate(meta.start_date, { dateStyle: "long" })} it turned
                {formatMoney(meta.config.initial_investment)} into
                {formatMoney(meta.backtest_results.final_portfolio_value)}. The S&P 500 with dividends turned it into
                {formatMoney(meta.benchmark_results.final_portfolio_value)}.
            </p>
        </div>
        <Table.Root>
            <Table.Header>
                <Table.Row>
                    <Table.Head><span class="sr-only">Figure</span></Table.Head>
                    <Table.Head class="text-right whitespace-normal">Walk-forward</Table.Head>
                    <Table.Head class="py-2 text-right whitespace-normal">S&P 500 with dividends</Table.Head>
                </Table.Row>
            </Table.Header>
            <Table.Body>
                {#each comparison as row}
                    <Table.Row>
                        <Table.Cell class="text-muted-foreground">{row.label}</Table.Cell>
                        <Table.Cell class="text-right font-semibold tabular-nums">{row.portfolio}</Table.Cell>
                        <Table.Cell class="text-right tabular-nums">{row.index}</Table.Cell>
                    </Table.Row>
                {/each}
            </Table.Body>
        </Table.Root>
    </section>

    <Card.Root>
        <Card.Content>
            <WalkForwardChart points={result.points} {quarters} {selected} onselect={select} />
        </Card.Content>
    </Card.Root>

    <section class="space-y-4">
        <div class="flex flex-wrap items-center gap-2">
            <h2 class="w-full text-xl font-semibold sm:mr-auto sm:w-auto">Funds held</h2>
            <Button variant="outline" size="icon" aria-label="Previous quarter" disabled={selected === 0} onclick={() => select(selected - 1)}>
                <ChevronLeft class="size-4" />
            </Button>
            <Select.Root type="single" value={quarter.date} onValueChange={(date) => select(quarters.findIndex((q: any) => q.date === date))}>
                <Select.Trigger class="w-[250px] tabular-nums" aria-label="Quarter">{period(quarter)}</Select.Trigger>
                <Select.Content class="max-h-80">
                    {#each [...quarters].reverse() as q (q.date)}
                        <Select.Item value={q.date}>{period(q)}</Select.Item>
                    {/each}
                </Select.Content>
            </Select.Root>
            <Button variant="outline" size="icon" aria-label="Next quarter" disabled={selected === quarters.length - 1} onclick={() => select(selected + 1)}>
                <ChevronRight class="size-4" />
            </Button>
        </div>

        <p class="max-w-prose text-muted-foreground">
            The portfolio returned {change(portfolioReturn(quarter))} in this period and the S&P 500 {change(quarter.benchmark_return)}.
            {quarter.num_qualified} of {meta.num_funds_screened} funds passed the filter on {formatDate(quarter.date)}.
        </p>

        {#if quarter.selected.length}
            <div class="rounded-md border">
                <Table.Root>
                    <Table.Header>
                        <Table.Row>
                            <Table.Head>Fund</Table.Head>
                            <Table.Head class="text-right">Share</Table.Head>
                            <Table.Head class="hidden text-right sm:table-cell">Sharpe ratio then</Table.Head>
                            <Table.Head class="hidden text-right md:table-cell">Invested</Table.Head>
                            <Table.Head class="hidden text-right md:table-cell">Worth at the end</Table.Head>
                            <Table.Head class="text-right">Return</Table.Head>
                        </Table.Row>
                    </Table.Header>
                    <Table.Body>
                        {#each quarter.selected as fund (fund.cik)}
                            <Table.Row>
                                <Table.Cell class="font-medium whitespace-normal">
                                    <a href="{base}/funds/{fund.cik}" class="rounded-sm hover:underline focus-visible:outline-2 focus-visible:outline-ring">{fund.name}</a>
                                </Table.Cell>
                                <Table.Cell class="text-right tabular-nums">{formatPercent(fund.weight)}</Table.Cell>
                                <Table.Cell class="hidden text-right tabular-nums sm:table-cell">{fund.sharpe.toFixed(2)}</Table.Cell>
                                <Table.Cell class="hidden text-right tabular-nums md:table-cell">{formatMoney(fund.value_start)}</Table.Cell>
                                <Table.Cell class="hidden text-right tabular-nums md:table-cell">{formatMoney(fund.value_end)}</Table.Cell>
                                <Table.Cell class="text-right font-medium tabular-nums {gainColor(fund.fund_return)}">{change(fund.fund_return)}</Table.Cell>
                            </Table.Row>
                        {/each}
                    </Table.Body>
                </Table.Root>
            </div>
        {:else}
            <p>No fund passed the filter on this date, so the money stayed in cash.</p>
        {/if}

        <details>
            <summary class="w-fit cursor-pointer rounded-sm py-2 text-sm text-muted-foreground hover:text-foreground focus-visible:outline-2 focus-visible:outline-ring">All quarters as a table</summary>
            <div class="mt-2 max-w-3xl rounded-md border">
                <Table.Root>
                    <Table.Header>
                        <Table.Row>
                            <Table.Head>From</Table.Head>
                            <Table.Head class="text-right">Walk-forward</Table.Head>
                            <Table.Head class="text-right">S&P 500</Table.Head>
                            <Table.Head class="text-right">Lead</Table.Head>
                        </Table.Row>
                    </Table.Header>
                    <Table.Body>
                        {#each [...quarters].reverse() as q (q.date)}
                            <Table.Row>
                                <Table.Cell class="tabular-nums">{formatDate(q.date)}</Table.Cell>
                                <Table.Cell class="text-right tabular-nums">{change(portfolioReturn(q))}</Table.Cell>
                                <Table.Cell class="text-right tabular-nums">{change(q.benchmark_return)}</Table.Cell>
                                <Table.Cell class="text-right tabular-nums">{change(portfolioReturn(q) - q.benchmark_return)}</Table.Cell>
                            </Table.Row>
                        {/each}
                    </Table.Body>
                </Table.Root>
            </div>
        </details>
    </section>

    <section class="grid gap-8 md:grid-cols-2">
        <div class="max-w-prose space-y-3">
            <h2 class="text-xl font-semibold">How it works</h2>
            <ul class="list-disc space-y-2 pl-5 text-muted-foreground">
                <li>
                    In mid-February, May, August and November, when the filings for the quarter are in, all funds go through
                    the filter on the home page: {filter.min_months / 12} years of filings without a long gap, a Sharpe
                    ratio of at least {filter.min_sharpe}, a Calmar ratio of at least {filter.min_calmar}, no fall deeper
                    than {formatPercent(-filter.max_drawdown, 0)}, and a return of at least
                    {formatPercent(filter.min_annualized_return, 0)} a year and {formatPercent(filter.min_total_return, 0)} in total.
                </li>
                <li>The {meta.config.top_n_funds} best by Sharpe ratio share the money in proportion to that ratio.</li>
                <li>Until the next date, each fund's copied portfolio follows its filings on the day they are published.</li>
                <li>
                    The test starts on the first of these dates on which at least {meta.config.min_qualifying_funds_at_start} funds passed.
                </li>
            </ul>
        </div>
        <div class="max-w-prose space-y-3">
            <h2 class="text-xl font-semibold">What makes it look better or worse than real life</h2>
            <ul class="list-disc space-y-2 pl-5 text-muted-foreground">
                <li>
                    The list of funds was drawn up in August 2025. Funds that had closed by then are missing, which flatters
                    the result.
                </li>
                <li>Trading costs and taxes are not deducted.</li>
                <li>
                    For companies that have since been delisted, only the quarter-end prices in the filings are left. Their
                    dividends are missing, and bonds are treated as cash.
                </li>
                <li>Filings only show long positions in US-listed securities. Shorts, options and foreign shares are not copied.</li>
            </ul>
        </div>
    </section>

    <p class="text-sm text-muted-foreground">Prices up to {formatDate(meta.end_date)}. Past results say nothing certain about future ones.</p>
</main>

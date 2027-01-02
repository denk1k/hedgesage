<script lang="ts">
    import ArrowDown from '@lucide/svelte/icons/arrow-down';
    import ArrowUp from '@lucide/svelte/icons/arrow-up';
    import { onMount, type Snippet } from 'svelte';
    import { base } from '$app/paths';
    import { formatDate, formatMoney, formatPercent, loadHoldings, type Holding } from '$lib/data';

    type Props = {
        cik: string;
        /** The day the report is about */
        reported?: string | null;
        /** Only the largest positions, with a link to the page that has them all */
        compact?: boolean;
        /** What else to say about the reports */
        children?: Snippet;
    };
    let { cik, reported, compact = false, children }: Props = $props();

    let holdings = $state.raw<Holding[]>();
    let hasFailed = $state(false);

    async function load() {
        hasFailed = false;
        try {
            holdings = await loadHoldings(cik);
        } catch {
            hasFailed = true;
        }
    }
    onMount(load);

    const columns = $derived(
        [
            { key: 'ticker', label: 'Ticker' },
            { key: 'nameOfIssuer', label: 'Company' },
            { key: 'allocation_percent', label: 'Share' },
            { key: 'value', label: 'Value' },
            { key: 'shares', label: 'Shares held' }
        ].slice(0, compact ? 3 : 5) as { key: keyof Holding; label: string }[]
    );

    // Large funds report thousands of holdings, and drawing them all at once freezes the page.
    const STEP = 500;
    // svelte-ignore state_referenced_locally
    let shown = $state(compact ? 6 : 100);

    let sortedBy = $state<keyof Holding>('allocation_percent');
    let ascending = $state(false);
    const rows = $derived(
        [...(holdings ?? [])].sort((a, b) => {
            const [x, y] = [a[sortedBy], b[sortedBy]];
            return (typeof x === 'string' ? x.localeCompare(y as string) : x - (y as number)) * (ascending ? 1 : -1);
        })
    );
    const total = $derived(rows.reduce((sum, { value }) => sum + value, 0));
    const largest = $derived(rows.reduce((max, { allocation_percent }) => Math.max(max, allocation_percent), 0));

    // Numbers start with the largest, names with A.
    function sortBy(key: keyof Holding) {
        ascending = key === sortedBy ? !ascending : key === 'ticker' || key === 'nameOfIssuer';
        sortedBy = key;
    }
</script>

{#if hasFailed}
    <p role="alert">The holdings could not be loaded.</p>
    <button class="button" type="button" onclick={load}>Retry</button>
{:else}
    <p class="muted">
        {#if holdings}
            <span>
                {#if rows.length}
                    {formatMoney(total)} in {rows.length.toLocaleString('en-US')} {rows.length === 1 ? 'position' : 'positions'}
                {:else}
                    No stocks or bonds
                {/if}{#if reported}{' '}on {formatDate(reported)}{/if}.
            </span>
        {:else}
            Loading the holdings…
        {/if}
        <span>{@render children?.()}</span>
    </p>
    {#if !holdings || rows.length}
        <table class:compact>
            <thead>
                <tr>
                    {#each columns as { key, label }}
                        {#if compact}
                            <th class={key}>{label}</th>
                        {:else}
                            <th class={key} aria-sort={key === sortedBy ? (ascending ? 'ascending' : 'descending') : undefined}>
                                <button type="button" onclick={() => sortBy(key)}>
                                    {label}
                                    {#if key === sortedBy}
                                        {#if ascending}<ArrowUp size={14} />{:else}<ArrowDown size={14} />{/if}
                                    {/if}
                                </button>
                            </th>
                        {/if}
                    {/each}
                </tr>
            </thead>
            <tbody>
                {#each rows.slice(0, shown) as row}
                    <tr>
                        <th scope="row" class="ticker">{row.ticker || 'N/A'}</th>
                        <td class="nameOfIssuer">{row.nameOfIssuer}</td>
                        <td class="allocation_percent">
                            <span class="bar" style:--length={row.allocation_percent / largest}></span>
                            {formatPercent(row.allocation_percent / 100, 2)}
                        </td>
                        {#if !compact}
                            <td class="value">
                                <span class="full">${row.value.toLocaleString('en-US', { maximumFractionDigits: 0 })}</span>
                                <span class="short">{formatMoney(row.value)}</span>
                            </td>
                            <td class="shares">{row.shares.toLocaleString('en-US')}</td>
                        {/if}
                    </tr>
                {:else}
                    {#each Array(6) as _}
                        <tr aria-hidden="true">{#each columns as { key }}<td class={key}>&nbsp;</td>{/each}</tr>
                    {/each}
                {/each}
            </tbody>
        </table>
    {/if}
    {#if rows.length > shown}
        <p class="more">
            {#if compact}
                <a href="{base}/funds/{cik}">All {rows.length.toLocaleString('en-US')} positions</a>
            {:else}
                <button class="button" type="button" onclick={() => (shown += STEP)}>Show {Math.min(STEP, rows.length - shown)} more</button>
                <span class="muted">{shown.toLocaleString('en-US')} of {rows.length.toLocaleString('en-US')} positions shown</span>
            {/if}
        </p>
    {/if}
{/if}

<style>
    p {
        font-size: var(--text-sm);
    }
    p span {
        display: inline-block; /* a sentence that does not fit moves to the next line as a whole */
    }
    table {
        margin-top: var(--space-xs);
        font-variant-numeric: tabular-nums;
    }
    thead button {
        display: inline-flex;
        align-items: center;
        gap: var(--space-2xs);
        margin: calc(-1 * var(--space-xs)) 0;
        padding: var(--space-xs) 0;
        border: 0;
        background: none;
        vertical-align: top;
        cursor: pointer;
    }
    thead [aria-sort] {
        color: var(--color-ink);
        font-weight: 500;
    }
    @media (hover: hover) {
        thead button:hover {
            color: var(--color-ink);
        }
    }
    thead button:active {
        color: var(--color-ink-2);
    }
    tbody th,
    tbody td {
        padding-block: var(--space-xs);
    }
    .ticker {
        width: 7rem;
    }
    tbody .ticker {
        font-weight: 500;
    }
    .nameOfIssuer {
        color: var(--color-ink-2);
        font-size: var(--text-sm);
    }
    thead .nameOfIssuer {
        color: var(--color-muted);
    }
    .allocation_percent {
        width: 38%;
        white-space: nowrap;
    }
    .bar {
        display: inline-block;
        width: calc((100% - 4.5rem) * var(--length));
        height: 8px;
        margin-right: var(--space-xs);
        border-radius: 0 2px 2px 0;
        background: var(--color-edge);
    }
    .value,
    .shares {
        text-align: right;
    }
    .short {
        display: none;
    }
    .more {
        display: flex;
        align-items: center;
        gap: var(--space-md);
        margin-top: var(--space-md);
    }
    .compact .ticker {
        width: 4.5rem;
    }
    .compact :is(tbody th, tbody td) {
        padding-block: var(--space-2xs);
    }
    .compact .nameOfIssuer {
        max-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    [role='alert'] + .button {
        margin-top: var(--space-sm);
    }
    @media (max-width: 40rem) {
        .ticker {
            width: 4.5rem;
        }
        .allocation_percent {
            width: auto;
            text-align: right;
        }
        .shares,
        .full,
        .bar {
            display: none;
        }
        .short {
            display: inline;
        }
        td,
        th {
            padding-right: var(--space-sm);
        }
    }
</style>

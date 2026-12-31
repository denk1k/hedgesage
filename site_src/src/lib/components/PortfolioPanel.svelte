<script lang="ts">
    import CloseIcon from '@lucide/svelte/icons/x';
    import { base } from '$app/paths';
    import { formatDate, formatPercent, fundName, loadHoldings, type Holding } from '$lib/data';
    import { chosen, toggle, weighting } from '$lib/portfolio.svelte';

    const weightings = {
        even: 'Distribute Evenly',
        sharpe_ratio_fund: 'Sharpe Ratio (Original)',
        calmar_ratio_fund: 'Calmar Ratio (Original)',
        total_return_fund: 'Total Return (Original)',
        sharpe_ratio_copy: 'Sharpe Ratio (Copied)',
        calmar_ratio_copy: 'Calmar Ratio (Copied)',
        total_return_copy: 'Total Return (Copied)',
        sharpe_ratio_copy_scaled: 'Sharpe Ratio (Copied Scaled)',
        calmar_ratio_copy_scaled: 'Calmar Ratio (Copied Scaled)',
        total_return_copy_scaled: 'Total Return (Copied Scaled)'
    };

    let dialog: HTMLDialogElement;
    let isDownloading = $state(false);
    let message = $state('');

    const funds = $derived([...chosen].map(([cik, fund]) => ({ cik, fund, name: fundName(fund.name) })));
    const shares = $derived.by(() => {
        // A fund with a negative ratio gets no money rather than a negative share.
        const parts = funds.map(({ fund }) => (weighting.by === 'even' ? 1 : Math.max(0, fund.backtest_results?.[weighting.by] ?? 0)));
        const sum = parts.reduce((a, b) => a + b, 0);
        return parts.map((part) => (sum ? part / sum : 1 / parts.length));
    });

    async function download() {
        message = '';
        isDownloading = true;
        const holdings = await Promise.all(funds.map(({ cik }) => loadHoldings(cik).catch(() => [] as Holding[])));
        isDownloading = false;

        // Holdings without a known ticker cannot be bought, so the others share their part.
        const buyable = holdings.map((held) => held.filter(({ ticker }) => ticker && ticker !== 'N/A'));
        const missing = funds.filter((_, i) => !buyable[i].length).map(({ name }) => name);
        if (missing.length) {
            message = `Found nothing to buy in the latest report of ${missing.join(' and ')}. Remove ${missing.length > 1 ? 'them' : 'it'} or try again.`;
            return;
        }

        const portfolio = new Map<string, number>();
        buyable.forEach((held, i) => {
            const total = held.reduce((sum, { allocation_percent }) => sum + allocation_percent, 0);
            for (const { ticker, allocation_percent } of held)
                portfolio.set(ticker, (portfolio.get(ticker) ?? 0) + (allocation_percent / total) * shares[i]);
        });
        const csv = ['Ticker,Percentage Allocation', ...[...portfolio].map((row) => row.join(','))].join('\n');
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }));
        link.download = 'portfolio_allocations.csv';
        link.click();
        URL.revokeObjectURL(link.href);
    }
</script>

<button class="button" class:primary={chosen.size} type="button" onclick={() => dialog.showModal()}>
    Create a portfolio{#if chosen.size}<span class="count">{chosen.size}</span>{/if}
</button>

<!-- A click on the dialog itself is one beside the panel. Escape closes it too. -->
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog bind:this={dialog} aria-labelledby="portfolio-title" onclick={(e) => e.target === dialog && dialog.close()} onclose={() => (message = '')}>
    <div class="panel">
        <div class="head">
            <h2 id="portfolio-title">Create a portfolio</h2>
            <button class="button icon bare edge" type="button" aria-label="Close" onclick={() => dialog.close()}><CloseIcon size={20} /></button>
        </div>

        {#if funds.length}
            <div class="weighting">
                <label for="weighting">Weight by</label>
                <select id="weighting" class="field" bind:value={weighting.by}>
                    {#each Object.entries(weightings) as [value, label]}
                        <option {value}>{label}</option>
                    {/each}
                </select>
            </div>
            <ul>
                {#each funds as { cik, fund, name }, i (cik)}
                    <li>
                        <div>
                            <a href="{base}/funds/{cik}" onclick={() => dialog.close()}>{name}</a>
                            <!-- Some funds stopped reporting years ago. -->
                            {#if fund.reported}<p class="muted">Holdings of {formatDate(fund.reported)}</p>{/if}
                        </div>
                        <span class="number">{formatPercent(shares[i])}</span>
                        <button class="button icon bare edge" type="button" aria-label="Remove {name}" onclick={() => toggle(cik, fund)}>
                            <CloseIcon size={16} />
                        </button>
                    </li>
                {/each}
            </ul>
            <div class="foot">
                <p class="muted">The file lists every stock these funds last reported, with its share of the portfolio.</p>
                <button class="button primary" type="button" onclick={download} disabled={isDownloading}>
                    {isDownloading ? 'Loading…' : 'Download CSV'}
                </button>
                <p class="loss" role="status">{message}</p>
            </div>
        {:else}
            <p class="none">
                No funds yet. Add them with the + in the <a href="{base}/" onclick={() => dialog.close()}>list of funds</a>.
            </p>
        {/if}
    </div>
</dialog>

<style>
    .count {
        min-width: 1.4em;
        margin-right: calc(-1 * var(--space-2xs));
        border-radius: 4px;
        background: var(--color-paper);
        color: var(--color-ink);
        font-size: var(--text-sm);
        font-variant-numeric: tabular-nums;
        line-height: 1.5;
        text-align: center;
    }
    dialog {
        width: min(30rem, 100%);
        height: 100dvh;
        max-width: none;
        max-height: none;
        margin: 0 0 0 auto;
        padding: 0;
        border: 0;
        border-left: 1px solid var(--color-edge);
        background: var(--color-paper);
        color: var(--color-ink);
        transition: transform var(--time-open) var(--ease-out);
    }
    dialog::backdrop {
        background: color-mix(in oklab, var(--color-paper-3) 70%, transparent);
    }
    @starting-style {
        dialog[open] {
            transform: translateX(var(--space-xl));
        }
    }
    .panel {
        display: flex;
        flex-direction: column;
        height: 100%;
        padding: var(--space-md) var(--space-lg) var(--space-lg);
    }
    .head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: var(--space-md);
    }
    .weighting {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: var(--space-2xs) var(--space-sm);
        padding-bottom: var(--space-lg);
        border-bottom: 1px solid var(--color-rule);
    }
    ul {
        margin: 0;
        padding: 0;
        overflow-y: auto;
        overscroll-behavior: contain;
        list-style: none;
    }
    li {
        display: grid;
        grid-template-columns: 1fr auto auto;
        align-items: center;
        gap: var(--space-sm);
        padding-block: var(--space-sm);
        border-bottom: 1px solid var(--color-rule);
        line-height: 1.3;
    }
    /* The icon here is smaller than the one that closes the panel, and stands under it. */
    li .edge {
        margin-right: calc((16px - var(--control)) / 2);
    }
    .foot {
        display: grid;
        justify-items: start;
        gap: var(--space-md);
        padding-top: var(--space-lg);
    }
    p {
        font-size: var(--text-sm);
    }
</style>

<script lang="ts">
    import ChevronLeft from '@lucide/svelte/icons/chevron-left';
    import ChevronRight from '@lucide/svelte/icons/chevron-right';

    let { current, last, href }: { current: number; last: number; href: (page: number) => string } = $props();

    // The first and the last page, and those next to the current one. 0 stands for a gap.
    const pages = $derived(
        [...new Set([1, current - 1, current, current + 1, last])]
            .filter((page) => page >= 1 && page <= last)
            .flatMap((page, i, all) => (i && page - all[i - 1] > 1 ? [0, page] : [page]))
    );
</script>

<nav aria-label="Pages">
    {#if current > 1}
        <a class="button icon bare" href={href(current - 1)} rel="prev" aria-label="Previous page"><ChevronLeft size={18} /></a>
    {/if}
    {#each pages as page}
        {#if page}
            <a class="button icon" class:bare={page !== current} href={href(page)} aria-label="Page {page}" aria-current={page === current ? 'page' : undefined}>{page}</a>
        {:else}
            <span class="muted">…</span>
        {/if}
    {/each}
    {#if current < last}
        <a class="button icon bare" href={href(current + 1)} rel="next" aria-label="Next page"><ChevronRight size={18} /></a>
    {/if}
</nav>

<style>
    nav {
        display: flex;
        align-items: center;
        gap: var(--space-2xs);
        font-variant-numeric: tabular-nums;
    }
    span {
        padding: 0 var(--space-xs);
    }
</style>

<script lang="ts">
    import { onMount } from 'svelte';
    import { base } from '$app/paths';
    import { page } from '$app/state';
    import FundDetails from '$lib/components/FundDetails.svelte';
    import Header from '$lib/components/Header.svelte';
    import { loadFundsAndMeta, type Fund } from '$lib/data';

    // A fund gets its page when the site is built. This shows the ones that were added since then.
    const cik = page.url.pathname.match(/\/funds\/(\d{10})\/?$/)?.[1];
    let found = $state.raw<Fund>();
    let meta = $state.raw<Record<string, any>>();
    let isSearching = $state(!!cik && page.status === 404);
    onMount(async () => {
        if (!isSearching) return;
        try {
            const [funds, allocationsMeta] = await loadFundsAndMeta();
            [found, meta] = [funds[cik!], allocationsMeta[cik!]];
        } catch (e) {
            console.error('The list of funds could not be loaded:', e);
        }
        isSearching = false;
    });

    const title = $derived(
        isSearching ? 'Looking for this fund…' : page.status === 404 ? 'There is no page at this address' : 'This page could not be opened'
    );
</script>

{#if found}
    <FundDetails cik={cik!} fund={found} {meta} />
{:else}
    <Header />

    <main class="container">
        <h1>{title}</h1>
        {#if !isSearching}
            <p>{page.status === 404 ? 'The fund may have been removed, or the address has a typo.' : 'Reload it, or try again later.'}</p>
            <a class="button" href="{base}/">See all funds</a>
        {/if}
    </main>
{/if}

<svelte:head>
    {#if !found}<title>{title} | HedgeSage</title>{/if}
</svelte:head>

<style>
    main {
        display: grid;
        justify-items: start;
        gap: var(--space-md);
        padding-block: var(--space-2xl);
    }
    p {
        color: var(--color-ink-2);
    }
</style>

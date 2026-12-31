<script lang="ts">
    import { base } from '$app/paths';
    import { page } from '$app/state';
    import Header from '$lib/components/Header.svelte';

    const title = $derived(page.status === 404 ? 'There is no page at this address' : 'This page could not be opened');
</script>

<svelte:head>
    <title>{title} | HedgeSage</title>
</svelte:head>

<Header />

<main class="container">
    <h1>{title}</h1>
    <p>{page.status === 404 ? 'The fund may have been removed, or the address has a typo.' : 'Reload it, or try again later.'}</p>
    <a class="button" href="{base}/">See all funds</a>
</main>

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

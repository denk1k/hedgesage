<script lang="ts">
    import GithubIcon from '@lucide/svelte/icons/github';
    import { base } from '$app/paths';
    import { page } from '$app/state';
    import logo from '$lib/assets/logo.svg?no-inline';
    import PortfolioPanel from './PortfolioPanel.svelte';

    const pages = [
        { path: '/', label: 'Funds' },
        { path: '/walk-forward', label: 'Walk-forward test' }
    ];
</script>

<header>
    <div class="container">
        <a class="logo" href="{base}/" aria-label="HedgeSage">
            <svg viewBox="10 32 759 206" aria-hidden="true"><use href="{logo}#logo" /></svg>
        </a>
        <nav aria-label="Main">
            {#each pages as { path, label }}
                <a href="{base}{path}" aria-current={page.url.pathname === base + path ? 'page' : undefined}>{label}</a>
            {/each}
        </nav>
        <PortfolioPanel />
        <a class="button icon bare edge" href="https://github.com/denk1k/hedgesage" aria-label="Source code on GitHub">
            <GithubIcon size={20} />
        </a>
    </div>
</header>

<style>
    header {
        border-bottom: 1px solid var(--color-rule);
    }
    .container {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0 var(--space-xs);
    }
    .logo {
        padding-block: var(--space-md);
        color: var(--color-ink);
    }
    .logo svg {
        width: 133px;
        height: 36px;
        fill: currentColor;
    }
    nav {
        display: flex;
        gap: var(--space-lg);
        margin: 0 auto -1px var(--space-lg);
    }
    nav a {
        padding-block: var(--space-lg);
        border-bottom: 2px solid transparent;
        color: var(--color-muted);
        font-weight: 500;
        text-decoration: none;
        white-space: nowrap;
    }
    nav a[aria-current] {
        border-color: var(--color-ink);
        color: var(--color-ink);
    }
    @media (hover: hover) {
        nav a:hover {
            color: var(--color-ink);
        }
    }
    @media (max-width: 48rem) {
        .logo {
            margin-right: auto;
            padding-block: var(--space-sm);
        }
        .logo svg {
            width: 118px;
            height: 32px;
        }
        nav {
            order: 1;
            width: 100%;
            margin-left: 0;
        }
        nav a {
            padding-block: var(--space-sm);
        }
    }
</style>

<script lang="ts">
 import GithubIcon from "@lucide/svelte/icons/github";
 import { Button } from "$lib/components/ui/button/index.js";
 import CreatePortfolioDrawer from "$lib/components/CreatePortfolioDrawer.svelte";
 import { base } from "$app/paths";
 import { page } from "$app/state";

 // Without a list, the portfolio drawer loads all funds when it is opened.
 export let funds: [string, any][] | null = null;
 export let defaultAllocationStrategy = "sharpe_ratio_copy";

 const pages = [
    { path: "/", label: "Funds" },
    { path: "/walk-forward", label: "Walk-forward test" },
 ];
</script>

{#snippet navigation(className: string)}
    <nav aria-label="Main" class={className}>
        {#each pages as { path, label }}
            <a
                href="{base}{path}"
                aria-current={page.url.pathname === base + path ? "page" : undefined}
                class="rounded-md px-3 py-2 text-sm whitespace-nowrap text-muted-foreground hover:text-foreground aria-[current=page]:bg-secondary aria-[current=page]:text-foreground"
            >
                {label}
            </a>
        {/each}
    </nav>
{/snippet}

<header class="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur-sm supports-[backdrop-filter]:bg-background/60">
    <div class="container mx-auto flex h-20 items-center justify-between gap-4 p-4">
        <div class="flex items-center gap-6">
            <a href="{base}/" class="flex shrink-0 items-center space-x-2">
                <img
                    src="https://raw.githubusercontent.com/denk1k/hedgesage/refs/heads/main/logo-transparent-cropped.png"
                    alt="HedgeSage Logo"
                    class="h-10 w-auto sm:h-12"
                />
            </a>

            <div class="hidden lg:block h-8 w-px bg-border"></div>

            <p class="hidden lg:block text-sm text-muted-foreground max-w-md leading-tight">
                Hedge fund backtesting and portfolio creation via live positions based on past performance and risk analysis.
            </p>
        </div>

        <div class="flex items-center gap-2">
            {@render navigation("hidden gap-1 md:flex")}
            <CreatePortfolioDrawer
                {funds}
                {defaultAllocationStrategy}
            />
            <Button
                href="https://github.com/denk1k/hedgesage"
                variant="ghost"
                size="icon"
                aria-label="Source code on GitHub"
            >
                <GithubIcon class="size-5" />
            </Button>
        </div>
    </div>
</header>

<div class="lg:hidden border-b bg-background">
    <div class="container mx-auto space-y-3 p-4 text-sm text-muted-foreground">
        {@render navigation("-ml-3 flex gap-1 md:hidden")}
        <p>Hedge fund backtesting and portfolio creation via live positions based on past performance and risk analysis.</p>
    </div>
</div>

<script lang="ts">
    import { metricKeys, metrics, type Metric } from '$lib/metrics';

    let { value = $bindable() }: { value: Metric } = $props();
</script>

<div class="switch">
    <fieldset>
        <legend class="visually-hidden">Strategy</legend>
        {#each metricKeys as key}
            <label>
                <input type="radio" name="strategy" value={key} bind:group={value} />
                <span class="key" style:background={metrics[key].color}></span>
                {metrics[key].label}
            </label>
        {/each}
    </fieldset>
    <p class="muted">{metrics[value].explanation}</p>
</div>

<style>
    .switch {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: var(--space-xs) var(--space-md);
    }
    fieldset {
        display: flex;
        margin: 0;
        padding: 0;
        border: 1px solid var(--color-edge);
        border-radius: var(--radius);
    }
    label {
        position: relative;
        display: flex;
        align-items: center;
        gap: var(--space-xs);
        height: calc(var(--control) - 2px);
        padding: 0 var(--space-sm);
        color: var(--color-muted);
        font-weight: 500;
        white-space: nowrap;
        cursor: pointer;
    }
    label + label {
        border-left: 1px solid var(--color-edge);
    }
    label::after {
        content: '';
        position: absolute;
        inset: -5px 0;
    }
    label:has(:checked) {
        background: var(--color-paper-2);
        color: var(--color-ink);
    }
    label:has(:focus-visible) {
        outline: 2px solid var(--color-focus);
        outline-offset: 2px;
    }
    @media (hover: hover) {
        label:hover {
            color: var(--color-ink);
        }
    }
    input {
        position: absolute;
        width: 1px;
        height: 1px;
        opacity: 0;
    }
    p {
        flex: 1 1 20rem;
        max-width: 60ch;
        font-size: var(--text-sm);
        line-height: 1.4;
    }
    @media (max-width: 40rem) {
        fieldset {
            width: 100%;
        }
        label {
            flex: 1 1 auto;
            justify-content: center;
            padding: 0 var(--space-2xs);
            font-size: var(--text-sm);
        }
        .key {
            width: 12px;
        }
    }
</style>

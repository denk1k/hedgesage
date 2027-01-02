<script lang="ts">
    import FundDetails from '$lib/components/FundDetails.svelte';

    let { data } = $props();
</script>

{#key data.cusip}
    <FundDetails cik={data.cusip} fund={data.fundData} meta={data.meta} />
{/key}

import { readRepoJson } from '$lib/server/repository';

export const prerender = true;

export const load = () => ({
    funds: readRepoJson('top_funds.json'),
    allocationsMeta: readRepoJson('sec/allocations_meta.json')
});

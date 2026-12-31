import { error } from '@sveltejs/kit';
import { readRepoJson } from '$lib/server/repository';
import type { EntryGenerator, PageServerLoad } from './$types';

export const prerender = true;

const funds = readRepoJson('top_funds.json');
const allocationsMeta = readRepoJson('sec/allocations_meta.json');

// "cusip" in the address is really the CIK of the fund.
export const entries: EntryGenerator = () => Object.keys(funds).map((cusip) => ({ cusip }));

export const load: PageServerLoad = ({ params: { cusip } }) => {
    if (!funds[cusip]) error(404, 'Fund not found');
    return { cusip, fundData: funds[cusip], meta: allocationsMeta[cusip] };
};

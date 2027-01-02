import type { Fund } from '$lib/data';
import { passes, usual, usuallyJudgedOn } from '$lib/filter';
import { readRepoJson } from '$lib/server/repository';

export const prerender = true;

/** The page is built with the funds that pass the usual filter. All of them would be several megabytes. */
export function load() {
    const meta = readRepoJson('sec/allocations_meta.json');
    const tested = Object.entries<Fund>(readRepoJson('top_funds.json')).filter(([, fund]) => fund.backtest_results);
    const passing = tested.filter(([, fund]) => passes(fund.backtest_results!, usual, usuallyJudgedOn));
    return {
        total: tested.length,
        funds: Object.fromEntries(passing),
        allocationsMeta: Object.fromEntries(passing.map(([cik]) => [cik, meta[cik]]))
    };
}

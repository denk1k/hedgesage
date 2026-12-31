import { SvelteMap } from 'svelte/reactivity';
import type { Fund } from './data';

/** The funds chosen for a portfolio, by CIK, with the day their latest report is about. All pages share them. */
export const chosen = new SvelteMap<string, Fund & { reported?: string }>();

export const toggle = (cik: string, fund: Fund, reported?: string) =>
    chosen.has(cik) ? chosen.delete(cik) : chosen.set(cik, { ...fund, reported });

/** What decides how much of the portfolio each fund gets */
export const weighting = $state({ by: 'sharpe_ratio_copy_scaled' });

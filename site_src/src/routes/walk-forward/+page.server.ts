import { readRepoFile, readRepoJson } from "$lib/server/repository";

export const prerender = true;

export const load = () => ({
    meta: readRepoJson("sec/pit_etf_meta.json"),
    values: readRepoFile("sec/pit_etf_backtest_values.csv"),
});

// Everything on the site comes from CSV and JSON files on the main branch of this repository.
// Pages are built with the files of that day, and the browser then loads the current ones.
const SOURCE =
    import.meta.env.VITE_DATA_URL ?? 'https://raw.githubusercontent.com/denk1k/hedgesage/refs/heads/main';

async function load(path: string, signal?: AbortSignal): Promise<Response> {
    const response = await fetch(`${SOURCE}/${path}`, { signal });
    if (!response.ok) throw new Error(`Could not load ${path} (HTTP ${response.status}).`);
    return response;
}

export const loadJson = async (path: string) => (await load(path)).json();
export const loadText = async (path: string, signal?: AbortSignal) => (await load(path, signal)).text();

let funds: Promise<Record<string, any>> | undefined;
/** All funds with their results, loaded once per visit. */
export function loadFunds() {
    funds ??= loadJson('top_funds.json').catch((e) => {
        funds = undefined; // so the next call tries again
        throw e;
    });
    return funds;
}

/** Rows of a CSV file as objects. Company names can contain commas and are quoted then. */
export function parseCsv(text: string): Record<string, string>[] {
    const [header, ...rows] = text
        .trim()
        .split(/\r?\n/)
        .map((line) =>
            [...line.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(
                (field) => field[1]?.replaceAll('""', '"') ?? field[2]
            )
        );
    return rows.map((row) => Object.fromEntries(header.map((name, i) => [name.trim(), row[i] ?? ''])));
}

export type Point = { date: Date } & Record<string, any>;

/** A daily series: a date column and numbers in every other column. */
export const parseSeries = (text: string): Point[] =>
    parseCsv(text).map(({ date, ...values }) => ({
        date: new Date(date.slice(0, 10)), // midnight UTC
        ...Object.fromEntries(Object.entries(values).map(([name, v]) => [name, v === '' ? null : +v]))
    }));

export const loadBacktest = async (cik: string, signal?: AbortSignal) =>
    parseSeries(await loadText(`sec/backtests/${cik}_backtest_values.csv`, signal));

export type Holding = {
    ticker: string;
    nameOfIssuer: string;
    value: number;
    shares: number;
    allocation_percent: number;
};

/** The latest reported holdings of a fund, largest first. */
export const loadHoldings = async (cik: string): Promise<Holding[]> =>
    parseCsv(await loadText(`sec/allocations/${cik}.csv`)).map((row) => ({
        ticker: row.ticker,
        nameOfIssuer: row.nameOfIssuer,
        value: +row.value,
        shares: +row.shares,
        allocation_percent: +row.allocation_percent
    }));

/** Dates are midnight UTC, so without a time zone they show as the day before in America. */
export const formatDate = (date: Date | string, options: Intl.DateTimeFormatOptions = { dateStyle: 'medium' }) =>
    new Date(date).toLocaleDateString('en-US', { ...options, timeZone: 'UTC' });

/** 1234567 as $1.23M */
export const formatMoney = (value: number) =>
    new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        notation: 'compact',
        maximumFractionDigits: 2
    }).format(value);

export const formatPercent = (share: number, digits = 1, sign: 'auto' | 'exceptZero' = 'auto') =>
    new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
        signDisplay: sign
    }).format(share);

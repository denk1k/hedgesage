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

export type Fund = {
    name: string;
    /** More numbers of the same fund at the SEC */
    other_ciks?: string[];
    earliest_filing_date?: string | null;
    backtest_results?: Record<string, any>;
};

let funds: Promise<[Record<string, Fund>, Record<string, any>]> | undefined;
/** All funds with their results, and the dates of their reports, loaded once per visit. */
export function loadFundsAndMeta() {
    funds ??= Promise.all([loadJson('top_funds.json'), loadJson('sec/allocations_meta.json')]).catch((e) => {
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

let index: Promise<Map<number, number>> | undefined;
/** The level of the S&P 500 with dividends on every trading day, loaded once per visit. */
function loadIndex() {
    index ??= loadText('sec/sp500_total_return.csv').then(
        (text) => new Map(parseSeries(text).map((day) => [+day.date, day.SP500_total_return])),
        (e) => {
            index = undefined; // so the next chart tries again
            console.error('The charts are shown without the S&P 500:', e);
            return new Map();
        }
    );
    return index;
}

/** The value of a fund's portfolios on every trading day, and the level of the S&P 500 (null if it could not be loaded). */
export async function loadBacktest(cik: string, signal?: AbortSignal): Promise<Point[]> {
    const [values, levels] = await Promise.all([loadText(`sec/backtests/${cik}_backtest_values.csv`, signal), loadIndex()]);
    let level: number | null = null; // a day without one keeps the last
    return parseSeries(values).map((point) => ({ ...point, index: (level = levels.get(+point.date) ?? level) }));
}

export type Holding = {
    ticker: string;
    nameOfIssuer: string;
    value: number;
    shares: number;
    allocation_percent: number;
};

/** The latest reported holdings of a fund, largest first. A fund without any files one row with a value of 0. */
export const loadHoldings = async (cik: string): Promise<Holding[]> =>
    parseCsv(await loadText(`sec/allocations/${cik}.csv`))
        .map((row) => ({
            ticker: row.ticker,
            nameOfIssuer: row.nameOfIssuer,
            value: +row.value,
            shares: +row.shares,
            allocation_percent: +row.allocation_percent
        }))
        .filter((row, _, { length }) => length > 1 || row.value > 0);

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

/** Both signs leave out the minus of a number that is rounded to zero. */
export const formatPercent = (share: number, digits = 1, sign: 'negative' | 'exceptZero' = 'negative') =>
    new Intl.NumberFormat('en-US', {
        style: 'percent',
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
        signDisplay: sign
    })
        .format(share)
        .replace('-', '−');

export const formatRatio = (value: number) => (+value.toFixed(2) || 0).toFixed(2).replace('-', '−');

/** Whether a formatted number is below zero. A change of −0.04% is shown as 0.0%, which is no loss. */
export const isLoss = (text: string) => text.startsWith('−');

// Fund names come from the SEC in capitals. Words written differently from "Capital" are listed here.
const SPELLINGS = new Map(
    (
        'AB AG AM AP AQR ARS AS BAMCO BB BNY CIBC CREF DE DIFC DS FIAM FIL GP HK HMI IFP II III IMC ING JAG JANA JB LGIM LIM ' +
        'LLLP LP LPL MAI MAK MO NA NISA NV NWAM NWI ORIX PAR PEAK6 PKO PNO SA SBI SCGE SEI SFE SSGA STRS TCI TIAA UBS UFJ UK US ' +
        'al Bros Co Corp et ETFs GmbH Inc Ltd Lynn plc Pte Pty Sarl ' +
        'AllianceBernstein AltaRock AssetMark BlackRock BofA ClariVest ClearBridge JPMorgan MetLife NatWest NetEase NewEdge ' +
        'PanAgora ProFund RhumbLine SignatureFD StepStone ValueAct WindAcre'
    )
        .split(' ')
        .map((word) => [word.toUpperCase(), word])
);
const SMALL_WORDS = new Set('AM AND AS DE FOR IN OF ON THE VOOR'.split(' '));

/** SLATE PATH CAPITAL LP as Slate Path Capital LP */
export const fundName = (name: string) =>
    name
        .replace(/ \.(?=\W|$)| (?=,)|\/$/g, '') // "COMPANY ., LTD." is how some names are stored
        .replace(/[A-Z0-9']+/g, (word, at: number, all: string) => {
            const inside = /[\w,] $/.test(all.slice(0, at)) && /^ \w/.test(all.slice(at + word.length));
            if (inside && SMALL_WORDS.has(word)) return word.toLowerCase();
            if (SPELLINGS.has(word)) return SPELLINGS.get(word)!;
            if (word.length === 1 || !/[AEIOUY]/.test(word)) return word; // initials and abbreviations
            return word.replace(/^(MC)?(.)(.*)$/, (_, mc, first, rest) => (mc ? 'Mc' : '') + first + rest.toLowerCase());
        });

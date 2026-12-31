import { formatPercent, formatRatio } from './data';

/** The three ways a fund's filings are simulated. The colours are in tokens.css. */
export const metrics = {
    copy: {
        label: 'Copied',
        rebalances: 'Rebalances on filing dates',
        explanation:
            'Buys the fund’s reported holdings on the day each filing is published, up to 45 days after the quarter ends. Bonds and anything else without a price stay in cash.',
        color: 'var(--series-copy)'
    },
    copy_scaled: {
        label: 'Copied (Scaled)',
        rebalances: 'Rebalances on filing dates, scaled to 100%',
        explanation: 'Like “Copied”, but scaled up so that the holdings with a price add up to 100% of the portfolio.',
        color: 'var(--series-copy-scaled)'
    },
    fund: {
        label: 'Original',
        rebalances: 'Rebalances at the end of the quarter',
        explanation:
            'Buys the reported holdings on the last day of the quarter, before anyone could copy them. This is not the fund’s own return: filings leave out shorts, options, foreign stocks, cash and fees.',
        color: 'var(--series-fund)'
    }
} as const;

export type Metric = keyof typeof metrics;
export const metricKeys = Object.keys(metrics) as Metric[];

/** What is known about each strategy of a fund. In top_funds.json the name is followed by the strategy: sharpe_ratio_copy. */
export const figures = {
    total_return: { label: 'Total', format: (value: number) => formatPercent(value, 0, 'exceptZero') },
    annualized_return: { label: 'Per year', format: (value: number) => formatPercent(value) },
    sharpe_ratio: { label: 'Sharpe', format: formatRatio },
    calmar_ratio: { label: 'Calmar', format: formatRatio },
    max_drawdown: { label: 'Deepest fall', format: (value: number) => formatPercent(value) }
} as const;

export type Figure = keyof typeof figures;
export const figureKeys = Object.keys(figures) as Figure[];

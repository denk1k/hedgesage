/** The three ways a fund's filings are simulated. Colours are tokens in app.css. */
export const metrics = {
    copy: {
        label: 'Copied',
        tooltip:
            "Buys the fund's reported holdings on the day each filing is published, up to 45 days after the quarter ends. Bonds and anything else without a price stay in cash.",
        suffix: '_copy',
        color: 'var(--series-copy)'
    },
    copy_scaled: {
        label: 'Copied (Scaled)',
        tooltip: 'Like "Copied", but scaled up so that the holdings with a price add up to 100% of the portfolio.',
        suffix: '_copy_scaled',
        color: 'var(--series-copy-scaled)'
    },
    fund: {
        label: 'Original',
        tooltip:
            "Buys the reported holdings on the last day of the quarter, before anyone could copy them. This is not the fund's own return: filings leave out shorts, options, foreign stocks, cash and fees.",
        suffix: '_fund',
        color: 'var(--series-fund)'
    }
} as const;

export type Metric = keyof typeof metrics;

/** The same, in the form the chart component wants. */
export const chartConfig = Object.fromEntries(
    Object.entries(metrics).map(([key, { label, color }]) => [`PortfolioValue_${key}`, { label, color }])
);

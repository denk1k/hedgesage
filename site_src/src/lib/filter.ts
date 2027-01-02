import type { Metric } from './metrics';

/** The filter on the start page. Null sets no limit. */
export type Limits = Record<'months' | 'total' | 'annualized' | 'sharpe' | 'calmar' | 'fall', number | null>;
/** runner_do_point_in_time_backtests.py tests the same ones. */
export const usual: Limits = { months: 120, total: 150, annualized: 10, sharpe: 0.5, calmar: 0.3, fall: 40 };
export const none: Limits = { months: null, total: null, annualized: null, sharpe: null, calmar: null, fall: null };
export const usuallyJudgedOn: Metric = 'copy';

function monthsSince(day: string) {
    const [start, now] = [new Date(day), new Date()];
    return (now.getFullYear() - start.getFullYear()) * 12 + now.getMonth() - start.getMonth();
}

/** Whether one strategy of a fund, by its results, is within the limits. */
export const passes = (results: Record<string, any>, limits: Limits, metric: Metric) =>
    (
        [
            [results[`sharpe_ratio_${metric}`], limits.sharpe],
            [results[`calmar_ratio_${metric}`], limits.calmar],
            [results[`max_drawdown_${metric}`], limits.fall && -Math.abs(limits.fall) / 100],
            [results[`total_return_${metric}`], limits.total && limits.total / 100],
            [results[`annualized_return_${metric}`], limits.annualized && limits.annualized / 100],
            [monthsSince(results[`start_date_${metric}`]), limits.months]
        ] as [number, number | null][]
    ).every(([value, least]) => least === null || value >= least);

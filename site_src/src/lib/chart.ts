import { scaleLinear } from 'd3-scale';
import { formatDate, type Point } from './data';

const DAY = 86_400_000;

/** The point closest to a moment. Points are in order of time. */
export function nearest(points: Point[], moment: Date | number): Point {
    let [low, high] = [0, points.length - 1];
    while (high - low > 1) {
        const middle = (low + high) >> 1;
        if (+points[middle].date <= +moment) low = middle;
        else high = middle;
    }
    return +moment - +points[low].date < +points[high].date - +moment ? points[low] : points[high];
}

/** The label of a mark on a time axis: a day, a month or a year, as the length of the axis calls for. */
export const markDate = (date: Date, [from, to]: Date[]) =>
    formatDate(
        date,
        +to - +from < 120 * DAY
            ? { month: 'short', day: 'numeric' }
            : date.getUTCMonth()
              ? { month: 'short', year: 'numeric' }
              : { year: 'numeric' }
    );

/** Round amounts for a logarithmic axis: 1, 2, 5, 10, 20 and so on, or even steps when the range is small. */
export function markAmounts(low: number, high: number): number[] {
    if (high / low < 6) return scaleLinear().domain([low, high]).ticks(4);
    const marks: number[] = [];
    for (let power = 10 ** Math.floor(Math.log10(low)); power <= high; power *= 10)
        marks.push(...[1, 2, 5].map((step) => step * power).filter((mark) => mark >= low && mark <= high));
    return marks;
}

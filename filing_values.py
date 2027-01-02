'''
Repairs values in the stored filings that cannot be right.

Funds make typing mistakes: a digit too many, or one value in dollars in a table in thousands. That
position then looks 10 or 1,000 times as large as it is, which is enough to make it most of the
portfolio. Other values lost their first digit. Some whole tables are not in dollars, and a few funds
filed the values in the place of the numbers of shares. The other funds that hold the same securities
show what they cost at the end of the quarter.

A value that does not fit the number of shares can still be right. Some funds file a holding under the
code of another security, or with the number of shares before a split, or they do not give the face
value of their bonds. So a value is only replaced if nothing but a mistake explains it.
'''
import concurrent.futures
import glob
import os

import numpy as np
import pandas as pd

from fetch_hedge_fund_allocations import (NO_CUSIP, PAST_ALLOCATIONS_DIR, is_cusip, normalize_cusip,
                                          past_allocation_path, stored_reports)

# A price counts as known if this many funds, and more than half of them, report about the same one.
MIN_FUNDS = 2
# A value is wrong if it is this many times more or less than the number of shares is worth.
TOLERANCE = np.log(5)
# Two numbers are about the same if they differ by less than a quarter.
SAME = np.log(1.25)
# A digit too many makes a value exactly 10 times as high. The funds do not agree that well on the prices of bonds.
EXACT, EXACT_BOND = 0.03, 0.08
# If only the first digit of a value is missing, the other digits show the price of a stock to the cent.
EXACT_DIGITS = 0.0003
# On the price of a share at the end of a quarter, the funds agree better.
EXACT_PRICE = 0.02
# Hardly any share costs more than 1,000 dollars. Above that, 3 times the price of the other funds is a mistake.
EXPENSIVE, TOO_EXPENSIVE = np.log(1000), np.log(3)
# Shares whose codes look like those of bonds.
NO_BONDS = ('00B', '46432F', '46434V', '46435G', '46435U')
# The class A share of Berkshire Hathaway does cost more, and funds mix up the codes of the classes.
BERKSHIRE = ('084670', '084990175')
# Mistakes that move less than this share of the portfolio stay as they were filed.
MIN_EFFECT = 0.01
# Only who has more than $100 million must file. Later, a fund can hold less, but hardly anything below this.
SMALLEST = 2_000_000
A_QUARTER_AGO = pd.Timedelta(days=200)
# These numbers are not the number of shares: a tenth of it (RBS, when it took Citizens Financial public), the face
# value of preferred shares (Invesco), shares traded in Tokyo at 1,000 times the price, a hundredth of the face value.
RIGHT_VALUES = {('0000844150', '174610105'), ('0000914208', 'N31738110'), ('0001283718', '606822104'),
                ('0001167212', '549463AK3')}


def _read(path):
    '''Value and number of shares per CUSIP, as stored.'''
    rows = pd.read_csv(path, usecols=['cusip', 'value', 'shares'], dtype={'cusip': str})
    rows['cusip'] = [normalize_cusip(c) for c in rows['cusip']]
    return rows[rows['cusip'] != NO_CUSIP].groupby('cusip').sum()


def _bonds(rows):
    '''Is a security a bond? Then the code has a letter in its last part, and the "shares" are its face value.

    00B3BQMF6 is the code of a share in London, B3BQMF6, and BlackRock has run out of numbers for its ETFs.
    '''
    return rows.index.str[6:8].str.contains('[A-Z]') & ~rows.index.str.startswith(NO_BONDS)


def _prices(rows):
    '''Price per CUSIP in dollars, whatever unit the filing is stored in.'''
    price = (rows['value'] / rows['shares'])[(rows['value'] > 0) & (rows['shares'] > 0)]
    # A bond costs about 1 dollar per dollar of its face value, a share about 30. The upper quartile is
    # not misled by funds that hold many warrants for a few cents.
    typical = price.where(~_bonds(price), price * 30).quantile(0.75)
    return price * (0.001 if typical > 1000 else 1000 if typical < 1 else 1)


def _known_prices(filings):
    '''Price per CUSIP in dollars, for the securities on whose price the funds agree.'''
    prices = pd.concat([_prices(rows) for rows in filings])
    # Nobody pays 10 dollars for a bond with a face value of 1 dollar: then the value or the number is something else.
    prices = prices[~_bonds(prices) | prices.between(0.02, 10)]
    price = prices.groupby(level=0).median()
    agree = (np.log(prices / price.reindex(prices.index)).abs() < SAME).groupby(level=0)
    return price[(agree.sum() >= MIN_FUNDS) & (agree.mean() > 0.5)]


def _prices_for(rows, prices):
    '''The known prices of what a fund holds, and of the shares of the companies whose bonds it holds.'''
    companies = rows.index[_bonds(rows)].str[:6]
    return prices[prices.index.isin(rows.index) | prices.index.str[:6].isin(companies)]


def _most_common(numbers):
    '''The middle of the largest group of numbers that are all the same but for SAME.'''
    numbers = np.sort(numbers)
    size = np.searchsorted(numbers, numbers + 2 * SAME, side='right') - np.arange(len(numbers))
    start = size.argmax()
    return np.median(numbers[start:start + size[start]])


def _unit(error):
    '''How much the values of a whole filing differ from dollars, and the part of the prices that then fit.'''
    known = error[np.isfinite(error)]
    if len(known) < 3:
        return 0, 0
    unit = _most_common(known)
    return unit, ((known - unit).abs() < SAME).mean()


def _unit_of_shares(error, bonds):
    '''The same according to the shares, if there are enough: some funds give the prices of bonds in percent.'''
    return _unit(error[~bonds] if np.isfinite(error[~bonds]).sum() >= 3 else error)


def _mixed_up(rows, prices):
    '''What is wrong with the columns of a filing, and a function that puts them right, or None.

    Some funds swap the value and the number of shares, others file the price in the place of the value. That is only
    sure if the prices fit then, and did not before.
    '''
    with np.errstate(divide='ignore', invalid='ignore'):
        value, shares, price = np.log(rows['value']), np.log(rows['shares']), np.log(prices.reindex(rows.index))
    known = np.isfinite(value - shares - price)
    if known.sum() < 3 or _unit(value - shares - price)[1] > 0.5:
        return None
    unit, fits = _unit(shares - value - price)
    if fits >= 0.8 and known.sum() >= 5:
        # Only funds with more than 100 million dollars have to file, so less than 10 million are thousands.
        dollars = 1000 if rows['shares'].sum() < 1e7 else 1
        return 'value and number of shares were swapped', lambda table: table.assign(
            value=table['shares'] * dollars, shares=table['value'] * np.exp(unit) * dollars)
    for unit in np.log([1, 1000, 1e6]):
        if ((value - price - unit)[known].abs() < EXACT_PRICE).mean() > 0.7:
            return 'it had the prices in the place of the values', lambda table: table.assign(
                value=table['value'] / np.exp(unit) * table['shares'])
    return None


def _to_dollars(rows, prices):
    '''What to multiply the values with. Some funds did not file in the unit that the SEC asks for, and a filing with
    many warrants for a few cents looks as if it were in thousands. Only 1,000 times too much is the unit: a tenth can
    also be the number of shares, and a thousandth the face value of bonds. And if next to nothing would be left, the
    values are right and the numbers of shares are in thousands.'''
    with np.errstate(divide='ignore', invalid='ignore'):
        error = np.log(rows['value'] / rows['shares'] / prices.reindex(rows.index))[~_bonds(rows)]
    unit, fits = _unit(error)
    thousands = round(unit / np.log(1000))
    sure = fits >= 0.7 and abs(unit - thousands * np.log(1000)) < (
        SAME if np.isfinite(error).sum() >= 5 else EXACT_PRICE)
    factor = 1000.0 ** -thousands if sure else 1
    return factor if factor >= 1 or rows['value'].sum() * factor > SMALLEST else 1


def _zeros(error, tolerance):
    '''How many zeros does a number have too many or too few? 0 if it is not 10, 100, 1,000... times the right one.'''
    zeros = (error / np.log(10)).round()
    return zeros.where((error - zeros * np.log(10)).abs() < tolerance, 0)


def _zeros_too_many(rows, bonds, filed, error, number_fits):
    '''How many zeros does the value of each bond have too many?

    Many funds multiply the face value by the price in percent, so that the value is 100 times too high.
    Others give the face value in hundreds or thousands, and then the value is right. A face value in
    dollars is nearly always a multiple of 1,000, and its value then looks far too large.
    filed, error: logarithms of the price in dollars, and of how many times the known price that is.
    number_fits: 1 or -1 if the fund held about this number before, or a number that goes with this value.
    '''
    values, others, face_values = rows['value'], rows['value'][~bonds], rows['shares'] % 1000 == 0
    tolerance = np.where(face_values, SAME, EXACT_BOND)
    zeros, right = _zeros(error, tolerance), error.abs() < tolerance
    if (zeros == 3).sum() > right.sum():  # this fund gives all its face values in thousands
        filed, error = filed - np.log(1000), error - np.log(1000)
        zeros, right = _zeros(error, tolerance), error.abs() < tolerance
    remove, half = pd.Series(0, rows.index), error.notna().sum() / 2
    if (error.notna() & ~right & (zeros == 0)).sum() > half:  # the numbers are not face values at all
        return remove
    for n in (1, 2, 4, 5):  # 1,000 times is always the face value in thousands
        group = zeros == n
        if number_fits[group].sum() < 0:
            continue
        too_large = values[group].median() > 1.7 * 10 ** (n / 2) * others.median()
        if face_values[group].mean() > 0.9 or too_large or right.sum() > half:
            remove[group] = n
            if group.sum() > right.sum():  # then it is how this fund values all its bonds
                remove[bonds & (filed > np.log(10 ** (n / 2)))] = n
        else:
            remove[group & (values > 2 * others.max())] = n
    return remove


def _prices_in_percent(rows, bonds, filed, error, number_fits, prices):
    '''Which values of bonds are about 100 times too high, but not exactly?

    Then the price is an old one, or nobody else holds the bond. But some funds file the shares of a company under
    the code of its bond, and that has the price of a share.
    '''
    values, others, face_values = rows['value'], rows['value'][~bonds], rows['shares'] % 1000 == 0
    zeros, right, known = _zeros(error, SAME), error.abs() < SAME, error.notna()
    percent = bonds & face_values & (zeros == 0) & (number_fits >= 0) & (
        error.between(*np.log([30, 300])) | ~known & filed.between(*np.log([20, 300])))
    if right.sum() <= known.sum() / 2:
        percent &= values > 17 * others.median()
    if (zeros == 2).sum() > right.sum():  # this fund gives the face values in hundreds
        percent &= False
    shares = np.log(prices[~_bonds(prices)])
    for cusip in percent.index[percent]:
        same_company = shares[shares.index.str[:6] == cusip[:6]]
        percent[cusip] = is_cusip(cusip) and not (same_company - filed[cusip]).abs().lt(0.01).any()
    return percent


def repaired_values(rows, prices, earlier=None, prices_then=None, factor=1):
    '''The values of a filing, with the ones replaced that cannot be right.

    rows, earlier: value and number of shares per CUSIP in this filing and in the one before.
    prices, prices_then: price per CUSIP according to the other funds, now and at the date of the one before.
    factor: what the values were multiplied with to have them in dollars.
    '''
    values, shares = rows['value'].astype(float), rows['shares'].where(rows['shares'] > 0).astype(float)
    bonds, nothing = _bonds(rows), pd.Series(np.nan, rows.index)
    held = own = then = rise = nothing
    if earlier is not None:
        held = earlier['shares'].where(earlier['shares'] > 0).reindex(rows.index).astype(float)
        rise = (values / earlier['value'].where(earlier['value'] > 0).reindex(rows.index)).where(values > 0)
        own = _prices(earlier).reindex(rows.index)
        then = nothing if prices_then is None else prices_then.reindex(rows.index)
    with np.errstate(divide='ignore', invalid='ignore'):
        filed, price, own, then = (np.log(p) for p in (values / shares, prices.reindex(rows.index), own, then))
        # The prices of the shares show in which unit the fund files.
        error = filed - price
        unit, fits = _unit_of_shares(error, bonds)
        # If most prices are wrong, the numbers of shares are, and the values are all there is.
        if fits < 0.7:
            return values
        filed -= unit
        unit_then, fits_then = _unit_of_shares(own - then, bonds)
        own = own - unit_then if fits_then >= 0.7 else own
        # What only this fund holds should cost about as much as it did in its last filing.
        alone, price = price.isna(), price.fillna(own)
        error, error_then = filed - price, (own - then).fillna(own - price)
        zeros = _zeros(error, np.where(alone, SAME, EXACT))

        # Was the number of shares about the same before? Or would it be, if the value is right?
        from_shares, from_value = (np.log(number / held).abs() for number in (shares, shares * np.exp(error)))
        was_right, unchanged = error_then.abs() < TOLERANCE / 2, (filed - own).abs() < TOLERANCE / 2
        steady = was_right & ~unchanged & (from_shares < SAME) & ~alone
        # Only the other funds have a new price: a split, and this fund gives the old number and price.
        split = was_right & unchanged & ~(np.log(shares / held) > TOLERANCE / 2)
        # A price that was wrong before by any other factor is the right price of another security.
        typing_mistake = (zeros > 0) & ~split & (own.isna() | was_right | (_zeros(error_then, EXACT) > 0))
        # The price of a share that nobody else holds can rise tenfold, and one without a market is often a guess.
        typing_mistake &= ~alone | (zeros > 1) & (from_shares < SAME) & (price > np.log(0.01))
        # If a fund leaves out the number of shares, the price is too high as well, but the position is not.
        known_number = values * np.exp(-error / 2) > values.median()
        too_expensive = (filed > EXPENSIVE) & (error > TOO_EXPENSIVE) & ~split & ~alone & known_number
        mistake = (typing_mistake | too_expensive) & ~rows.index.str.startswith(BERKSHIRE)
        too_high = ~bonds & (mistake | steady & (error > TOLERANCE)) & ~(from_value < from_shares)
        right = shares * np.exp(price + unit)
        # A value that is too low does little harm, and it may be the number of shares that is wrong.
        too_low = (error < -TOLERANCE) & (_zeros(error, SAME) < 0) & steady | (values == 0) & held.notna() & ~alone
        # But nobody has a hundredth of a number by accident, and some values are in dollars unlike the rest.
        hundredth = (_zeros(error, EXACT) < -1) & was_right & (from_shares < TOLERANCE)
        in_dollars = (abs(unit - np.log(factor)) > TOLERANCE) & (error + unit - np.log(factor)).abs().lt(EXACT_PRICE) & (
            price < EXPENSIVE) & (np.isfinite(error[~bonds & ~alone]).sum() >= 3)
        too_low |= (hundredth | in_dollars) & ~bonds & ~alone & (right < 10 * values.max())
        number_fits = np.sign(from_value - from_shares).where(was_right, 0)
        # Or the first digit is missing: 1,782,817,546 instead of 11,782,817,546.
        place = 10 ** (np.floor(np.log10(values)) + 1)
        digit = ((right - values) / place).round()
        no_first_digit = digit.between(1, 9) & ((values + digit * place) / right - 1).abs().lt(EXACT_DIGITS)
        bond_error = error.where(bonds & ~alone)
        too_large = _prices_in_percent(rows, bonds, filed, bond_error, number_fits, prices)
        # A face value in thousands makes the price look 1,000 times too high, but it does not raise the value and make
        # it by far the largest.
        too_large |= (_zeros(bond_error, SAME) == 3) & (from_shares < SAME) & (
            values > 2 * values.nlargest(2).min()) & (np.log(rise / rise.median() / 1000).abs() < np.log(2))
        values = values / 10.0 ** _zeros_too_many(rows, bonds, filed, bond_error, number_fits)
        values = values.mask(too_large, (values / 100).where(alone, right))
        return values.mask(too_high | too_low | no_first_digit & ~bonds & ~alone, right).fillna(rows['value'])


def _write(stored, path):
    stored['allocation_percent'] = stored['value'] / stored['value'].sum() * 100
    stored = stored.sort_values('allocation_percent', ascending=False, kind='stable')
    stored.to_csv(path + '.tmp', index=False)
    os.replace(path + '.tmp', path)


def _repair(job):
    '''Corrects one stored filing. Returns a line about its largest mistake, or None.'''
    path, earlier, rows, prices, prices_then = job
    if rows['value'].sum() <= 0:
        return None
    mixed_up, factor, whole = _mixed_up(rows, prices), _to_dollars(rows, prices), None
    if mixed_up or factor != 1:
        stored = pd.read_csv(path, dtype={'cusip': str, 'ticker': str}, keep_default_na=False)
        mistake, put_right = mixed_up or (
            'it was not in dollars', lambda table: table.assign(value=table['value'] * factor))
        _write(put_right(stored), path)
        rows, whole = put_right(rows), f'the whole filing: {mistake}'
    values = repaired_values(rows, prices, _read(earlier) if earlier else None, prices_then, factor)
    for cik, cusip in RIGHT_VALUES:
        if cik in path and cusip in rows.index:
            values[cusip] = rows['value'][cusip]
    effect = (values / values.sum() - rows['value'] / rows['value'].sum()).abs()
    if effect.sum() / 2 < MIN_EFFECT:
        return whole
    stored = pd.read_csv(path, dtype={'cusip': str, 'ticker': str}, keep_default_na=False)
    cusip = stored['cusip'].map(normalize_cusip)
    factor = cusip.map(values / rows['value'].where(rows['value'] > 0))
    missing = factor.isna() & ~cusip.duplicated()  # the value was zero
    right = (stored['value'] * factor).where(factor.notna(), cusip.map(values).where(missing)).fillna(0)
    stored['value'] = right.where(cusip.isin(values.index), stored['value'])  # a position can lack its code
    worst = (values - rows['value']).abs().idxmax()
    line = (f"{stored['nameOfIssuer'][cusip == worst].iloc[0]} ({worst}) "
            f"from {rows['value'][worst]:,.0f} to {values[worst]:,.0f}")
    _write(stored, path)
    return line


def _filings(report, pool):
    '''The stored filings of all funds for one quarter, and the prices according to them.'''
    paths = sorted(glob.glob(os.path.join(PAST_ALLOCATIONS_DIR, '*', f'{report}.csv')))
    filings = list(pool.map(_read, paths, chunksize=8))
    return paths, filings, _known_prices(filings) if filings else pd.Series(dtype=float)


def repair_quarter(report, pool):
    '''Corrects the stored filings of all funds for one quarter. Returns {cik: its largest mistake}.'''
    last_quarter = (pd.Timestamp(report) - pd.offsets.QuarterEnd()).strftime('%Y-%m-%d')
    prices_then = _filings(last_quarter, pool)[2]
    paths, filings, prices = _filings(report, pool)
    jobs = {}
    for path, rows in zip(paths, filings):
        cik = os.path.basename(os.path.dirname(path))
        before = ([None] + [r for r in stored_reports(cik) if r < report])[-1]
        recent = before and pd.Timestamp(report) - pd.Timestamp(before) < A_QUARTER_AGO
        jobs[cik] = (path, past_allocation_path(cik, before) if recent else None, rows, _prices_for(rows, prices),
                     _prices_for(rows, prices_then) if before == last_quarter else None)
    return {cik: line for cik, line in zip(jobs, pool.map(_repair, jobs.values(), chunksize=8)) if line}


def repair_values(reports):
    '''Corrects the stored filings of some quarters. Returns the CIKs of the funds that had mistakes.'''
    changed = set()
    with concurrent.futures.ProcessPoolExecutor() as pool:
        for report in sorted(reports):
            for cik, line in repair_quarter(report, pool).items():
                print(f'{cik} {report}: corrected {line}')
                changed.add(cik)
    return changed

'''
Holdings from the plain-text 13F reports that were filed until mid-2013.

Every fund laid out its own table, so nothing here relies on fixed columns: a position is a line with a
security code (CUSIP) and the two amounts after it, the value and the number of shares. The cover page
says what all positions add up to, which shows whether a report was read completely.
'''
import collections
import csv
import html
import itertools
import math
import re
import statistics

NUMBER = r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+'
AMOUNT = re.compile(rf'-?\$?\(?\$?({NUMBER}|\d(?:\.\d+)?E[+-]\d\d)\)?((?:SH|PRN|SOLE|DEF|OTH|NONE|YES)[A-Z0-9,]*|[WR]TS?|X)?')
CUT_OFF = re.compile(r'\d{1,3}(?:,\d{3})*,\d{0,2}')  # 31,950, or 16,18 at the edge of a column
NOTHING = {'-', '--', '---', '$-', '$--', 'NIL', '?', '#VALUE!'}
# What stands behind the two amounts: the kind of security, or who decides about it.
KIND = re.compile(r'SH|PRN|SOLE?|DEF|OTH|XX?$|PUT|CALL|YES')
GLUED = re.compile(r'\$?\d[\d,.]{7,}(?:SH[A-Z]?|PRN)?')
LAST_CELLS = ('SH', 'PRN', 'PUT', 'CALL', 'SOLE', 'SHARED', 'DEFINED', 'DFND', 'OTHER', 'NONE')
OPTION = re.compile(r'\b(PUT|CALL|CLL|OPTION)S?\b|\b(SHS?|PRN)\s+(?:[CP]|CAL)(?:\s|$)|'
                    r'\d\s+[CP]\s*(?:$|\s(?:SOLE|SHARED|DEFINED|DFND|OTHER|X)\b)')
TOTALS = re.compile(r'\b(SUB)?TOTALS?\b|\bAGGREGATE\s+[\d$]|\bCOLUMN\s+\d|<PAGE>|</TABLE>|DATA\s+RECORDS|'
                    r'FAIR\s+MARKET|\bPAGE\b')
CUSIP = re.compile(r'(?:[0-9]{3}[0-9A-Z]{3}|[A-Z][0-9]{3}[0-9A-Z]{2})[0-9A-Z]{2}[0-9]')
ISIN = re.compile(r'[A-Z]{2}[0-9A-Z]{9}\d')
# The countries whose international numbers contain the code. Abroad it begins with a letter.
WITH_CUSIP = 'US|CA|AN|PA|PR|(?:BB|BM|BS|CW|KY|LR|MH|NL|VG)(?=[A-Z])'
EXCEL = re.compile(r'\d\.\d+E\+\d{3}')  # takes the code 87612E106 for a number and shows 8.76E+110
LETTERS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ*@#'


def check_digit(code):
    values = [LETTERS.index(c) * (1 + i % 2) for i, c in enumerate(code[:8])]
    return str(-sum(v // 10 + v % 10 for v in values) % 10)


def is_cusip(code):
    return bool(CUSIP.fullmatch(code)) and check_digit(code) == code[8]


def is_isin(code):
    digits = [int(digit) for c in code for digit in str(LETTERS.index(c))]
    return sum(n if i % 2 == 0 else n // 5 + 2 * n % 10 for i, n in enumerate(reversed(digits))) % 10 == 0


def plain_number(text):
    return float(text.replace(',', ''))


def filled(word):
    '''Numbers that were cut off at the edge of their column get zeros for the missing digits.'''
    return f'{word:0<{word.rindex(",") + 4}}' if CUT_OFF.fullmatch(word) else word


def amount(word):
    if word in NOTHING:
        return 0.0
    match = AMOUNT.fullmatch(word)
    short = word[:1] == '-' or '(' in word and ')' in word  # a fund that sold shares short can write (1,500)
    return plain_number(match[1]) * (-1 if short else 1) if match else None


def unit(words, i):
    '''The word behind amount number i that says what it counts, if there is one.'''
    match = AMOUNT.fullmatch(words[i])
    return (match and match[2]) or (i + 1 < len(words) and bool(KIND.match(words[i + 1])))


def code_within(match):
    '''004 37P 107, or an international number: US00339B1070 is the one of the stock with the code 00339B107.'''
    word = match[0].replace(' ', '')
    code = word[-10:-1] if len(word) == 12 and is_isin(word) else word
    return code if is_cusip(code) else match[0]


def plain_text(content):
    text = content.decode('utf-8', errors='ignore') if isinstance(content, bytes) else content
    text = re.split(r'</(?:SEC|IMS)-HEADER>', text, maxsplit=1)[-1].replace('\r', '')
    text = re.sub(r'(?s)<PDF>.*?</PDF>|\nbegin 644 .*?\nend\n', '\n', text)
    if re.search(r'</t[dr]>', text, re.IGNORECASE):
        # A row can be written over several lines. All other lines stay: some have a cover page in HTML and a plain table.
        text = re.sub(r'(?is)<tr\b.*?(?=<tr\b|</tr>|</table>|$)', lambda row: ' '.join(row[0].split()), text)
        text = re.sub(r'(?i)(?=<t(?:able|r)\b)|</tr>|<br>|</p>|</div>', '\n', text)
        text = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'(?i)</t[dh]>', '\t', text)))
    lines = [' \t '.join(next(csv.reader([line]))) if re.search(r',"?[0-9A-Za-z]{8,9}"?,', line) else line
             for line in text.split('\n')]
    text = re.sub(r'[|"\xa0]|(?<=\s)\'(?=\w)', ' ', '\n'.join(lines)).upper()
    text = re.sub(r',(?<=\d,)\d{1,2}(?=(?:SH|PRN)\b)', lambda end: f'{end[0]:0<4}', text)  # 13,474,56SH: cut off
    text = re.sub(r'(?<=\d)\((SH|PRN)\)', r' \1 ', text)  # 800,000(SH)
    text = re.sub(r'(?<=\d/\d)(?=\w{5}[0-9A-Z] [A-Z]{2}\s)', ' ', text)  # 5.750% 5/1278762 AG: a title and a code
    text = re.sub(r'(?<=\d)(?=(?:CALL|PUT)S?\b)', ' ', text)  # 2,000,000CALL
    text = re.sub(r'(?<!\S)(\d{1,3})\.(?=\d{3},\d{3}(?!\S))', r'\1,', text)  # 1.951,577
    text = re.sub(r'(\S*\d)([ \t$]+\d{1,3})[ \t]+(?=,\d{3}(?!\d))',  # 9,188 1 ,597,990: a gap in the second number
                  lambda match: match[0] if is_cusip(match[1]) else match[1] + match[2], text)
    # 09-28-01 100000 BRCM.O 111320107 BROADCOM CORP 2030000 SOLE: the number of shares in front of the code
    text, count = re.subn(
        r'(?m)^[ \t]*\d+[-/]\d+[-/]\d\d[ \t]+([\d,]+)[ \t]+(?:[A-Z.]+[ \t]+)?(\w{8}\d)[ \t]{2,}(\S.*?)[ \t]{2,}([\d,.]+)'
        r'(?=[ \t]+SOLE|[ \t]*$)', r'\3  \2  \4  \1 SH', text)
    text = text.replace('QUANTITY', '') if count else text  # a heading for the order of the columns
    text = re.sub(r'(?<=[A-Z]\t) *(\d{1,3},\d{3},\d{3}) *(?=\t)',  # 742,718,109: a code that looks like a number
                  lambda match: code if is_cusip(code := match[1].replace(',', '').zfill(9)) else match[0], text)
    text = re.sub(r'(?<=\d)(\s+)PRIN\b', r'\1PRN ', text)
    text = re.sub(r'(?<=\d)M(?=\s+\d[\d,]*\s+(?:SH|PRN)\b)', '', text)  # 6,135M: in thousands, like all values
    text = re.sub(r'(?:(?<=  )|(?<=\t))\w{3} \w{3} \w{3}(?=\s\s)', code_within, text)
    text = re.sub(rf'(?<!\S)(?:{WITH_CUSIP})[0-9A-Z]{{9}}\d(?!\S)', code_within, text)
    # 30231G1002 instead of 30231G102: one fund wrote a zero in front of every check digit.
    zero = r'(?<!\S)([0-9A-Z]{8})0(\d)(?!\S)'
    if sum(is_cusip(code + digit) for code, digit in re.findall(zero, text)) > 100:
        text = re.sub(zero, lambda match: match[1] + match[2] if is_cusip(match[1] + match[2]) else match[0], text)
    # 084670108(A), 543885602-AR or 007903AL1$34,173.63: a mark or the value right behind the code
    text = re.sub(r'(?<!\S)(\w{8}\d)(-[A-Z]{2}(?!\S)|\([A-Z]\)|\*OL(?!\S)|(?=\$\d))',
                  lambda match: f'{match[1]:{max(10, len(match[0]))}}' if is_cusip(match[1]) else match[0], text)
    spaced = r'(?<=  )(\d{1,3}(?: \d{3})+)(?=\s*\n| {2})'  # 4 390 instead of 4,390
    if len(re.findall(spaced, text)) > 20 + 5 * len(re.findall(r'  \d{1,3},\d{3}(?= )', text)):
        text = re.sub(spaced, lambda match: match[1].replace(' ', ''), text)
    # 47.016 SOLE 800 NONE SOLE: the decision stands between the value and the number of shares.
    text = re.sub(r'(?<=\d)\s+SOLE\s+(\d[\d,.]*)\s*NONE\s+SOLE\b', r' \1 SH SOLE', text)
    # 692,033,492 692,033 13,821,320 SH: the value in dollars, and again in thousands.
    twice = [m for m in re.finditer(r'(?<!\S)(\d[\d,]*,\d{3})\s+(\d[\d,]*)(?=(?:\s+\d[\d,]*)?\s*SH\b)', text)
             if m[2].startswith(f'{(plain_number(m[1]) + 0.1) / 1000:,.0f}')]
    if 2 * len(twice) > max(20, len(re.findall(r'SH\b', text))):
        for match in reversed(twice):
            text = f'{text[:match.start()]} {text[match.start(2):]}'
    # In some tables, every line begins with the kind of the record: D for a position.
    positions = re.findall(r'(?m)^.*\b(?:SH|PRN)\b', text)
    if 2 * sum(bool(re.match(r'\s*D\s', line)) for line in positions) > max(6, len(positions)):
        text = re.sub(r'(?m)^([ \t]*)D(?=\s)', r'\1 ', text)
    # Two funds filed running text. A line can end anywhere, but a position ends with its voting rights.
    if 2 * len(re.findall(r'\bSOLE(?: \d[\d,]*)+ (?=[A-Z&])', text)) > max(20, text.count('SH SOLE')):
        start = re.search(r'.*\n.*SH\s+SOLE', text).start()
        table = re.sub(r'(?<!\w)(\w{8}\d)(?=\d+\.\d\d)', r'\1 ', ' '.join(text[start:].split()))
        text = text[:start] + '\n' + re.sub(r'(\bSOLE(?: \d[\d,]*)+) (?=\d?[A-Z&])', r'\1\n', table)
    return text


def join_codes(lines):
    '''Some tables break the codes over two lines: 14149Y, and 108 below it, in the line with the amounts.'''
    for number, line in enumerate(lines[:-1]):
        above = re.fullmatch(r'(\D*)(?<!\S)(?=\w*\d)(\w{6})\s*', line)  # nothing but the name can stand in front
        below = above and re.match(r'(.{%d})\s{0,3}(\w\w)\s{0,2}(\w)(?=\s+\$?\d)' % above.start(2), lines[number + 1])
        if below and is_cusip(above[2] + below[2] + below[3]):
            name = f'{above[1].strip()} {below[1].strip()}'.strip()
            lines[number + 1] = f'{name}  {above[2]}{below[2]}{below[3]}{lines[number + 1][below.end():]}'
    return lines


def unstack(lines):
    '''Some tables list one column below the other: the codes of a page, then the values, then the shares.'''
    lines = [line.strip().replace('$ ', '$') for line in lines]
    rows, start = [], 0
    while start < len(lines):
        end = start
        while end < len(lines) and re.fullmatch(r'(?=(?:.*\d){3})[0-9A-Z]{6,9}', re.sub('[ -]', '', lines[end])):
            end += 1
        size, stop = end - start, end
        while size > 2 and stop < len(lines) and amount(lines[stop]) is not None:
            stop += 1
        if size > 2 and stop - end in (2 * size, 3 * size, 4 * size):
            names, codes = lines[max(0, start - 2 * size):start], lines[start:end]
            for name, code, value, shares in zip(names, codes, lines[end:], lines[end + size:]):
                rows.append(f"{name}\t{re.sub('[ -]', '', code)}\t{value}\t{shares}\tSH")
        start = max(stop, start + 1)
    return rows


def join_blocks(lines):
    '''Some tables are cut in two: first all names with their codes, and further down the amounts in the same order,
    mostly with the names again.'''
    rows = [re.split(r'\s{2,}|\t', line.strip()) for line in lines if re.search(r'\w', line)]
    codes, heads, later, complete = [], [], [], []
    for number, row in enumerate(rows):
        place = next((i for i, cell in enumerate(row[1:], 1) if re.fullmatch(r'(?=(?:\w*\d){3})\w{8,9}', cell)
                      and (len(cell) == 9 or is_cusip('0' + cell))), None)
        if place is None:
            later += [row] if heads else []
        elif all(amount(cell) is not None for cell in row[place + 1:]) and len(row) < place + 3:
            heads.append(number)
            codes.append(row[place])
        else:
            complete.append(number)
    if len(heads) < 3 or len(complete) > len(heads) or 2 * sum(map(is_cusip, codes)) < len(heads) or (
            2 * sum(after - before == 1 for before, after in zip(heads, heads[1:])) < len(heads) - 1):
        return None
    named, tails, found = collections.defaultdict(list), [], {}
    for place, row in enumerate(later):
        start = next((i for i, cell in enumerate(row) if amount(cell)), 0)
        named[tuple(row[:start])].append(place)
        tails.append(row[start:])
    for number in heads:
        names = [tuple(rows[number][:end]) for end in range(len(rows[number]) - 1, 0, -1)]
        same = next((named[name] for name in names if named.get(name)), None)
        if same:
            found[number] = same.pop(0)
    last = -1
    for known, run in [(known, list(run)) for known, run in itertools.groupby(heads, found.__contains__)]:
        if known:
            last = found[run[-1]]
            continue
        # No names, or a name that needs two lines: the amounts that are left over at the same place.
        end = next((found[number] for number in heads if number > run[-1] and number in found), len(later))
        free = [place for place in range(last + 1, end) if len(tails[place]) > 1 and amount(tails[place][0])]
        if len(free) == len(run):
            found.update(zip(run, free))
    if len(found) < 0.8 * len(heads):
        return None
    return ['\t'.join(row + (tails[found[number]] if number in found else [])) for number, row in enumerate(rows)
            if number in found or number in complete]


def stated_total(text):
    '''The value of all positions according to the cover page.'''
    summary = re.search(r'REPORT\s+SUMMARY\s+[\d,]+\s+DATA\s+RECORDS\s+\$?([\d,]+)', text)
    for match in re.finditer(r'VALUE\s+TOTAL([^\n]*\n?[^\n]*\n?[^\n]*)', text):
        rest = re.sub(r"\(?\b(?:X|IN)?\s*\$?\s?\(?(?:1,?000|000)\b'?S?\)?|FORM\s+13F.*|LIST\s+OF.*|[_:$*]", ' ',
                      match[1], flags=re.DOTALL)
        number = re.search(r'\d[\d,.]*(?: \d{3}\b)*', rest)
        if number:
            number = re.sub(r'[, ]', '', number[0]).rstrip('.')
            return float(number if number.count('.') < 2 else number.replace('.', ''))
    return plain_number(summary[1]) if summary else None


def last_total(text):
    '''The first number in the last line of totals in the table.'''
    found = re.findall(r'\n[^\w\n]*(?:[A-Z]+ )?TOTALS?\b(?: [A-Z]+){0,3}[\s:$]*(\d[\d,]{3,}(?:\.\d+)?)', text)
    return plain_number(found[-1]) if found else None


def find_code(words, gaps, width, zeros=False, two_lines=False):
    '''(code, number of the first word behind it, value that is glued to it) of the security in a line.

    zeros: does the report print the zeros in front of a code? Every tenth number looks like a code without them.
    '''
    count = len(words)

    def lacks_zeros(i, code=None):
        code = code or words[i]  # right behind SOLE, it is a number of voting rights
        return (not zeros and len(code) < 9 and is_cusip(code.zfill(9))
                and not (i and re.match('SOLE|SHARED|NONE|DEF', words[i - 1])))

    def behind_a_code(i):
        return bool(i and re.search(r'\d[0-9A-Z]{4,}$|\d[0-9A-Z]{3}\d$', words[i - 1]))

    def is_value(i):
        '''Does word number i only look like a code, because the code stands right in front of it?'''
        mistyped = i and len(words[i - 1]) == width and CUSIP.fullmatch(f'{words[i - 1]}0'[:9])
        return i and words[i].isdigit() and bool(
            mistyped and not (width == 9 and with_amounts(i))  # or a number of the fund itself stands in front of it
            or any(is_cusip(''.join(words[j:i]).replace('-', '')) for j in range(max(0, i - 3), i)))

    def with_amounts(i):
        '''Do the value, the number of shares and their kind stand behind word number i?'''
        behind = [j for j in range(i + 1, min(i + 5, count)) if words[j] != '$'][:2]
        return (len(behind) == 2 and amount(words[behind[0]]) is not None and amount(words[behind[1]])
                and unit(words, behind[1]))

    def before_glued(i):
        '''Is word number i a code with both amounts behind it, printed without a space between them?'''
        code, behind = words[i], words[i + 1]
        if not GLUED.fullmatch(behind) or behind_a_code(i):
            return False  # with a code in front of it, it is the value
        # A value can look like a code without its leading zeros.
        return (len(code) == width or lacks_zeros(i) and amount(behind) is None
                or 5 < len(code) < 10 and bool(split_by_votes(behind, words[i + 2:])))

    def before_kind(i):
        '''Does the kind of the security stand between the two amounts? 00088630 83 SHRS 11200 SOLE'''
        return i + 3 < count and bool(re.match('SH|PRN', words[i + 2]) and amount(words[i + 3])) and (
            5 < len(words[i]) <= width == 8 or len(words[i]) > 6 and lacks_zeros(i))
    for i in range(1, count):  # 006848BH74733264046864000PRN: the code and both amounts, confirmed by the voting rights
        code, behind = words[i][:9], words[i][9:]
        if len(behind) > 7 and is_cusip(code) and GLUED.fullmatch(behind) and split_by_votes(behind, words[i + 1:]):
            return code, i + 1, behind
    # Whatever stands in front of it: $0.01 568240204 205 15,000 SH, or NASDAQ - 100 SHARES and S&P 500 2X ETF.
    for i in range(0 if two_lines else count - 2):
        if is_cusip(words[i].replace('-', '')) and with_amounts(i) and not is_value(i):
            return words[i].replace('-', ''), i + 1, None
    # The code stands in front of the two amounts.
    end = next((i for i in range(count - 1) if amount(words[i]) is not None and not is_cusip(words[i])
                and amount(words[i + 1]) and unit(words, i + 1)
                and not before_glued(i) and not before_kind(i)
                and not re.match('PUT|CALL', (words + [''])[i + 2])), count)  # 06 40 PUT: date and price of an option
    end = next((i for i in range(end) if GLUED.fullmatch(words[i]) and words[i + 1:i + 2] in (['SH'], ['PRN'])
                and not (is_cusip(words[i]) and not behind_a_code(i))), end)  # 105368203 SH BEN INT: a code and a title
    for i in range(end):
        word = words[i].replace('-', '')
        if EXCEL.fullmatch(word) and i and i + 2 < count and amount(words[i + 1]) and amount(words[i + 2]):
            return word, i + 1, None
        if re.fullmatch(r'\d{5}-\d{4}', words[i]):
            continue  # a ZIP code
        if is_cusip(word[:9]) and word[9:] in ('', '000', '.', '*', '**', 'C', 'U'):
            numbers = [w for w in words[:i] if amount(w) is not None]
            if numbers and word.isdigit() and (len(numbers) == i or TOTALS.search(' '.join(words[:i]))):
                return None  # a number in a line of totals
            if is_value(i):
                continue
            return word[:9], i + 1, None
    for i in range(end if width == 9 else 0):  # the title can be glued to it, for example RUSSELL 2000464287655
        word = words[i]
        if len(word) > 9 and is_cusip(word[-9:]) and not ISIN.fullmatch(word):
            both_follow = (i + 2 < count and amount(words[i + 1]) is not None and amount(words[i + 2])
                           and unit(words, i + 2))  # if not, the value can be glued to the end of the code
            if (both_follow or re.fullmatch(r'\d{0,2}/\d{1,2}[0-9A-Z]{9}', word)
                    or not (is_cusip(word[:9]) or re.fullmatch(r'\d+|.*[$#/].*', word))):
                return word[-9:], i + 1, None
    for i in range(end):  # in pieces: 025816 10 9 or 19122 T10 9
        code = words[i].replace('-', '')
        numbers = [w for w in words[:i] if amount(w) is not None]
        if not 5 <= len(code) < 9 or not code.isalnum() or not code[1:3].isdigit() or len(numbers) > 2 or (
                len(numbers) == 2 and not all(re.fullmatch(r'[1-9]\d{0,3}', w) for w in numbers)):
            continue  # two short ones can be part of the name, as in 1 800 FLOWERS or NASDAQ 100 TR UNIT SER 1
        for j in range(i + 1, min(i + 4, count)):
            piece = words[j].replace('-', '')
            if gaps[j] > 3 or not piece.isalnum() or len(piece) > 4 or (len(code) < 6 and piece.isdigit()):
                break
            code += piece
            if is_cusip(code) and (i or j + 1 == count or re.search('[A-Z]{2}', words[j + 1])):
                return code, j + 1, None
            if (len(code) == 8 and i and j + 2 < count and not is_cusip(code + words[j + 1]) and (
                    amount(words[j + 1]) and amount(words[j + 2]) or GLUED.fullmatch(words[j + 1])
                    and split_by_votes(words[j + 1], words[j + 2:]))):
                return code + check_digit(code), j + 1, None
        if (width == 9 and i and len(words[i]) > 6 and lacks_zeros(i) and i + 2 < count
                and amount(words[i + 1]) is not None and amount(words[i + 2])
                and not TOTALS.search(' '.join(words[:i]))):
            return words[i], i + 1, None
    if any(re.match(r'(SUB-?)?TOTALS?\b', word) for word in words):
        return None
    named = [bool(re.search('[A-Z]{2}', ' '.join(words[:i]))) for i in range(count)]
    candidates = []  # incomplete or mistyped: then two amounts have to follow
    for i in range(min(end + 1, count - 1)):
        # The name can be glued to it, but RUSSELL1000VAL is only a name.
        match = i < end and not re.fullmatch(r'\d+(SOLE|NONE|SH|PRN)', words[i]) and (
            re.fullmatch(rf'(?:[A-Z.(/&-]+(?=[A-Z]?\d\d))??((?=[A-Z]*\d)[0-9A-Z]{{{width}}})', words[i])
            or re.fullmatch(r'(?:[A-Z.(/&-]*[A-Z.(/&-])??((?=[A-Z]*[0-9])[0-9A-Z]{5,9})', words[i]))
        candidates.append((i, match and match[1]))
    for i, code in candidates:
        if code and (named[i] or not i) and before_glued(i) and (amount(words[i + 1]) is None or unit(words, i + 1)):
            return code, i + 1, None
    for i, code in candidates:
        behind = [i + 1, i + 3] if before_kind(i) else [
            j for j in range(i + 1, min(i + 5, count)) if words[j] != '$'][:2]
        if code and len(behind) == 2 and all(amount(words[j]) is not None for j in behind):
            digits = sum(c.isdigit() for c in code)
            if unit(words, behind[1]) or (named[i] and digits > 3 and (len(code) > 7 or lacks_zeros(i, code))):
                return code, i + 1, None
        elif named[i] and len(words[i]) > 9 and amount(words[i + 1]) is not None:
            code, value = cut_out(words[i], width)
            if code:
                return code, i + 1, value
    return None


def cut_out(word, width):
    '''(code, value) from a word such as 00282410102851, or (None, None).

    A code of eight characters can also have the end of the title in front of it, as in O05562210277489. It is the one
    that ends with a zero then, like nearly all codes of shares.
    '''
    cuts = [(word[i:i + width], word[i + width:]) for i in range(len(word) - width if width == 8 else 1)
            if re.fullmatch(r'[A-Z(.&/-]*|.*\(\d*', word[:i])]
    cuts = [(code, value) for code, value in cuts if CUSIP.match(f'{code:0<9}') and amount(value) is not None]
    return next((cut for cut in cuts if cut[0][-1] == '0'), cuts[0] if cuts else (None, None))


def split_by_votes(word, later):
    '''Value and number of shares that were printed without a space between them.

    The voting rights behind them repeat the number of shares, sometimes as a sum of two or three numbers.
    '''
    word = re.sub(r'[^\d,.]', '', word)
    places = [i for i, c in enumerate(word) if c.isdigit()]
    digits = re.sub(r'\D', '', word)
    votes = [re.sub(r'\D', '', w).lstrip('0') for w in later if re.fullmatch(r'(?:SOLE)?[\d,.]+', w)][:6]
    sums = {str(sum(int(v or 0) for v in votes[i:j])) for i in range(len(votes)) for j in range(i + 1, len(votes) + 1)}
    sums |= {s[:-n] + '0' * n for s in sums for n in (1, 2) if len(s) > 4}  # see plain_text()
    if digits in sums:
        return None  # only the number of shares
    for shares in sorted(sums, key=len, reverse=True):
        cut, end = len(digits) - len(shares), len(word)
        if len(shares) > 2 and digits.endswith(shares) and cut:
            while more := next((s for s in sums if len(s) > 4 and digits[:cut].endswith(s) and len(s) < cut), None):
                cut, end = cut - len(more), places[cut]
            return plain_number(word[:places[cut]]), plain_number(word[places[cut]:end])
    value = votes[0] if len(votes) == 1 else ''  # some funds repeat the value there by mistake
    if len(value) > 2 and digits.startswith(value) and re.fullmatch(r'[1-9]\d*0{3}', digits[len(value):]):
        return float(value), float(digits[len(value):])


def split_by_price(word, typical):
    '''The same without the help of the voting rights.'''
    word = re.sub(r'[^\d,.]', '', word)
    match = re.fullmatch(r'((?:\d{1,3}(?:,\d{3})+|\d+)\.\d\d)(\d[\d,]*)', word)
    if match and abs(math.log(max(plain_number(match[1]), .01) / max(plain_number(match[2]), .01) / typical)) < 7:
        return plain_number(match[1]), plain_number(filled(match[2]))
    # Each other place to cut changes the price by a factor of 100, so only one gives a normal price.
    best = None
    for i in range(1, len(word)):
        value, shares = word[:i], filled(word[i:])
        if re.fullmatch(NUMBER, value) and re.fullmatch(NUMBER, shares) and shares[0] != '0':
            value, shares = plain_number(value), plain_number(shares)
            if value and shares:
                distance = abs(math.log(value / shares / typical))
                best = min(best or (99, 0, 0), (distance, value, shares))
    return best and best[1:]


def find_amounts(words, start, typical):
    '''[(value, number of its word), (number of shares, number of its word)] from word number start on.'''
    found = []
    if start + 1 < len(words) and unit(words, start + 1):
        words = [*words[:start], filled(words[start]), filled(words[start + 1]), *words[start + 2:]]
    for i in range(start, len(words)):
        value = amount(words[i])
        if value is None and len(found) == 1:
            digits = re.sub(r'\D', '', words[i])
            if len(digits) > 7 and digits[:len(digits) // 2] * 2 == digits:  # 11,795,36511,795,365: printed twice
                value = float(digits[:len(digits) // 2])
            elif re.fullmatch(r'\d+(,\d{3})+', words[i]):  # 5804,770
                value = float(digits)
        if value is not None:
            found.append((value, i))
        elif not found and GLUED.fullmatch(words[i]):
            cut = split_by_votes(words[i], words[i + 1:]) or split_by_price(words[i], typical)
            return [(cut[0], i), (cut[1], i)] if cut else []
    for (value, i), (shares, j) in zip(found, found[1:]):
        if (j == i + 1 or words[i + 1] == '$') and shares and unit(words, j):
            votes = [f'{vote:.0f}' for vote, k in found if k > j]
            first = next(k for number, k in found if number)
            if i > first and 0 < shares < 100 and value > 99 and any(v.endswith(f'{value:.0f}') for v in votes):
                continue  # 772 40,000 1 SOLE 40,000: the number of a manager
            return [(value, i), (shares, j)]
    if found and unit(words, found[0][1]):  # a number of shares, without a value or glued to it
        i = found[0][1]
        cut = split_by_votes(words[i], words[i + 1:])
        if not cut and len(found) == 2 and found[1][1] == i + 2 and re.fullmatch(r'\d+\.\d{3,5}', words[i]):
            return found  # 15051.1662 SOLE 233460: the decision stands between the value and the number of shares
        if (not cut and GLUED.fullmatch(words[i]) and (len(re.sub(r'\D', '', words[i])) > 8 or len(found) < 2)
                and not re.match(r'\d{1,3}(,\d{3})+(\.\d\d)?\D*$', words[i])):
            cut = split_by_price(words[i], typical)
        if cut:
            return [(cut[0], i), (cut[1], i)]
    return found[:2]


def confirmed(row, key='shares'):
    '''Do the voting rights repeat the number of shares, as they should? The number of a manager can stand before them.'''
    votes = row.get('votes', ())
    return bool(row[key]) and row[key] in (*votes, sum(votes), sum(votes[1:]))


def check_votes(rows):
    '''Corrects single rows with the number of shares in front of the value, or without its first digits.'''
    prices = [r['value'] / r['shares'] for r in rows if r['value'] and r['shares']]
    typical = statistics.median(prices) if prices else 0
    for row in rows:
        value, shares = row['value'], row['shares']
        if confirmed(row) or not value or not shares or value == shares:
            continue
        if confirmed(row, 'value'):  # some funds repeat the value there by mistake
            if value > shares and value / shares > typical > 0:
                row['value'], row['shares'] = shares, value
            continue
        shares = f'{shares:.0f}'
        row['shares'] = next((vote for vote in row.get('votes', ()) if len(shares) > 2 and
                              re.fullmatch(rf'\d{{1,2}}{shares}', f'{vote:.0f}')), row['shares'])


def shares_first(lines):
    '''Do the headings name the number of shares before the value? None if they do not say.'''
    found = []
    for line in lines:
        value = re.search(r'\bVALUE|\bMARKET|\bMKT|\bMV\b|X ?\$? ?1,?000', line)
        shares = re.search(r'\bSHARES?\b|\bSHRS\b|\bQUANTITY|PRN|PRINCIPAL|\bAMOUNT|\bUNITS\b|\bPOSITION', line)
        if value and shares:
            found.append(shares.start() < value.start())
    return sum(found) * 2 > len(found) if found else None


def use_prices(rows):
    '''Corrects the rows of a table in which the prices were taken for the value or the number of shares. Were they?

    Only with a column of prices, the product of two columns is the third one.
    '''
    shares_held = [row for row in rows if not row['isOption']]
    priced = [(row, [row['numbers'][i:i + 3] for i in range(len(row['numbers']) - 2)])
              for row in shares_held if len(row.get('numbers', ())) > 2]
    for value, shares, price in itertools.permutations(range(3)):
        def fits(n):
            return min(n) > 0 and n[value] != n[shares] and any(
                abs(n[shares] * n[price] / k - n[value]) < max(0.01 * n[value], 0.6) for k in (1, 1000))
        # A digit that belongs to the code can stand in front of the three numbers.
        found = [(row, next(filter(fits, choices), choices[0])) for row, choices in priced]
        wrong = [(row, n) for row, n in found if (row['value'], row['shares']) != (n[value], n[shares])]
        if (sum(fits(n) for _, n in found) > max(2, 0.7 * len(found)) and 2 * len(wrong) > len(shares_held)
                and statistics.median(n[price] for _, n in found) < statistics.median(n[shares] for _, n in found)):
            for row, n in wrong:
                row.update(value=n[value], shares=n[shares], noValue=False, sharesFirst=False)
            return True
    return False


def complete_codes(rows, width):
    '''Codes that are too short lack either the leading zeros or the check digit, in the whole report.'''
    seven = [row['cusip'] for row in rows if len(row['cusip']) == 7]
    # Or the last two characters are missing, which are 0 and the check digit for nearly all shares.
    cut = (2 * len(seven) > sum(bool(row['cusip']) for row in rows)
           and 2 * sum(is_cusip(code.zfill(9)) for code in seven) < len(seven))
    for row in rows:
        code = row['cusip']
        if cut and 4 < len(code) < 8:
            code = code.zfill(7) + '0'
            row['cusip'] = code + check_digit(code)
            continue
        if width == 9 and 4 < len(code) < 9:
            row['cusip'] = code.zfill(9)
        elif width == 8 and re.fullmatch(r'[0-9A-Z]{8}|[0-9A-Z]{4}10', code) or len(code) == 7 and code.isdigit():
            row['cusip'], row['completed'] = code.zfill(8) + check_digit(code.zfill(8)), True


def code_width(text):
    '''9, or 8 if a report leaves out the check digit of every code.'''
    nine = eight = 0
    for word, behind in re.findall(r'(?<!\S)([0-9A-Z.]*\d[0-9A-Z]{5,})(?=\s+\$?\s*(\S+))', text):
        bare = word.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ.')
        if is_cusip(word[:9]) or is_cusip(bare[:9]) or (len(word) < 9 and is_cusip(word.zfill(9))):
            nine += 1
        elif (len(bare) == 8 or len(word) == 8 or len(bare) > 10) and amount(behind) is not None:
            eight += 1
    return 8 if eight > nine else 9


def prints_zeros(text):
    '''Do the codes have their leading zeros? In some reports, those of one manager have them and the others do not.'''
    printed = sum(map(is_cusip, re.findall(r'(?<!\S)0[0-9A-Z]{8}(?!\S)', text)))
    without = re.findall(r'[A-Z]\s+([1-9][0-9A-Z]{5,7})(?=\s+(?:\$\s*)?[\d,.]+\s+(?:SH\w*\s+)?[\d,.]+)', text)
    return printed > 2 + 20 * sum(is_cusip(code.zfill(9)) for code in without)


def read_holdings(content):
    '''The positions of a report: dicts with nameOfIssuer, cusip, value, shares, isOption and isShares.

    Values are in the unit of the report. A position can lack the code ('') or the number of shares (None).
    '''
    text = plain_text(content)
    width = code_width(text)
    zeros = prints_zeros(text)
    lines = join_codes([line for line in text.split('\n') if line.strip()])
    lines = unstack(lines) or join_blocks(lines) or lines
    if width == 8:  # GROUP02687410340,927.09: the value directly behind the code
        glued = re.compile(r'(?<!\S)((?:[A-Z.(/&-]{2,}?)?(?=[A-Z]{0,3}\d)[0-9A-Z]{8})(?=\d{1,3}(?:,\d{3})+)')
        lines = [glued.sub(r'\1 ', line) for line in lines]
    rows, group, prices, bonds, ends, first_line, last_row = [], [], [], [], None, None, None
    unfinished, value_below, listed, held, counted = None, False, 0, 0, 0
    split_lines = [list(re.finditer(r'\S+', line)) for line in lines]
    for number, line in enumerate(lines):
        spans = split_lines[number]
        words = [m[0] for m in spans]
        gaps = [0] + [b.start() - a.end() for a, b in zip(spans, spans[1:])]
        typical = statistics.median(prices[-50:]) if len(prices) > 4 else 0.03
        if 'PRN' in words:  # a bond costs about one dollar per dollar of its face value
            typical = statistics.median(bonds[-50:]) if len(bonds) > 4 else 1 if typical > 3 else 0.001
        found = find_code(words, gaps, width, zeros)
        if not found and len(words) > 1 and number + 1 < len(lines) and (
                len(words[-1]) in (8, 9) or len(words[-2]) == width and amount(words[-1])):
            below = [m[0] for m in split_lines[number + 1]]  # the amounts can stand in the next line
            found = find_code(words + below[:4], gaps + [1] * len(below[:4]), width, zeros, two_lines=True)
            found = found if found and len(words) - 1 <= found[1] <= len(words) else None
        if found and len(found[0]) == 6 and number + 1 < len(lines):
            rest = ''.join(m[0] for m in split_lines[number + 1][-2:])  # 451713, and 10 1 in the next line
            found = (found[0] + rest, *found[1:]) if is_cusip(found[0] + rest) else found
        if found:
            code, start, glued = found
            if glued:
                words[start - 1:start] = [code, glued]
                spans[start - 1:start] = [spans[start - 1]] * 2
            amounts = find_amounts(words, start, typical)
            before = re.split(r'\s{2,}|\t', line[:spans[start - 1].start()].strip())
            behind = line[spans[start - 1].end():]
            below = split_lines[number + 1] if number + 1 < len(lines) else []
            # One cell per line: the name, mostly a title, and then the code.
            if len(words) == 1 and number > 1 and len(below) < 3:
                before = [cell.strip() for cell in lines[number - 2:number]]
                if before[0][:1] == '<' or len(re.findall('[A-Z]', before[0])) < 2 or before[0] in LAST_CELLS:
                    del before[0]
            elif before[0] and not re.search('[A-Z]{2}', before[0]) and last_row not in (None, number - 1):
                # RUSSELL 2000 or COM PAR $0.01: the title goes on in front of the code, and the name stands above it.
                before[0] = re.split(r'\s{2,}|\t', lines[number - 1].strip())[0]
            # C and P can also be common and preferred stock, but not in the lines of the calls and puts.
            call_or_put = (before[-1], code[6:8]) in (('C', '90'), ('P', '95'))
            row = {'nameOfIssuer': before[0], 'cusip': code, 'value': None, 'shares': None, 'further': False,
                   'isOption': bool(OPTION.search(' '.join(before[1:]) + ' ' + behind)) or call_or_put,
                   'isShares': not re.search(r'\bPRN\b', behind)}
            key = 'value'
            if len(amounts) == 1 and unit(words, amounts[0][1]):
                # 100,000 SH, and only the value in the next line, between the code and the number of shares
                further = [m for m in below if amount(m[0]) is not None]
                if further:
                    value_below = len(further) == 1 and (
                        spans[start - 1].end() < further[0].start() < further[0].end() < spans[amounts[0][1]].start())
                key = 'shares' if value_below else 'value'
            row.update(zip((key, 'shares'), (a for a, _ in amounts)))
            row['numbers'] = [number for number in map(amount, words[start:]) if number is not None]
            if len(amounts) == 2:
                (value, i), (shares, j) = amounts
                first = bool(unit(words, i)) and not unit(words, j)
                # 5,000,000 PRN SOLE 5,000,000: no value, only the number of shares and again as voting rights
                row['noValue'] = first and value == shares
                row['sharesFirst'] = first and value != shares
                row['votes'] = [vote for vote in map(amount, words[j + 1:]) if vote]
            rows.append(row)
            group, last_row = [row], number
            first_line = number if first_line is None else first_line
            unfinished = row if len(amounts) < 2 else None
            ends = [spans[i].end() for _, i in amounts] if len(amounts) == 2 else ends
            if row['value'] and row['shares']:
                (prices if row['isShares'] else bonds).append(row['value'] / row['shares'])
            continue
        if line.strip() in ('SH', 'PRN') and last_row == number - 1:
            rows[-1]['isShares'], last_row = line.strip() == 'SH', number
            continue
        if line.strip() in ('C', 'P', 'CALL', 'PUT'):  # of the row above, or part of a heading
            if last_row == number - 1:
                rows[-1]['isOption'] = True
            continue
        if TOTALS.search(line):
            unfinished = None
            continue
        start = next((i for i, w in enumerate(words) if amount(w) is not None or GLUED.fullmatch(w)), None)
        if start is None or not rows:
            continue
        amounts = find_amounts(words, start, typical)
        if unfinished and re.search('[A-Z]{3}', line[:spans[start].start()]) and any(
                re.fullmatch(r'(?=(?:\w*\d){3})\w{9}', word) and not is_cusip(word) for word in words):
            unfinished = None  # the next security, often an option, with a code that does not exist
            continue
        if unfinished:
            name = re.split(r'\s{2,}|\t', line[:spans[start].start()].strip())[0]
            if not (name and unfinished['nameOfIssuer']):
                unfinished['isOption'] |= bool(OPTION.search(line))
            unfinished['nameOfIssuer'] = unfinished['nameOfIssuer'] or name  # the code stands alone above its row
            if unfinished['value'] is None:
                unfinished.update(zip(('value', 'shares'), (a for a, _ in amounts)))
            else:  # the number of shares can be cut off at the end of the line, but the voting rights repeat it
                unfinished['shares'] = max((a for a in map(amount, words) if a is not None), default=None)
            if unfinished['shares'] is not None:
                unfinished, last_row = None, number
            continue
        if len(amounts) == len(words) == 1 and ends and abs(spans[0].end() - ends[0]) < 3 and number + 1 < len(lines):
            below = split_lines[number + 1][0][0]
            if amount(below) and AMOUNT.fullmatch(below)[2]:  # the same security again, over two lines
                unfinished = dict(rows[-1], value=amounts[0][0], shares=None, further=True)
                rows.append(unfinished)
                group.append(unfinished)
                continue
        if len(amounts) < 2:
            continue
        (value, i), (shares, j) = amounts
        in_columns = ends and abs(spans[i].end() - ends[0]) < 3 and abs(spans[j].end() - ends[1]) < 3
        if not in_columns and not unit(words, j):
            continue
        named = bool(re.search(r'[A-Z]{3}', line[:spans[start].start()]))  # a security without a code
        same = value and all(abs(sum(r[key] or 0 for r in group) - amount) < 1.5
                             for key, amount in (('value', value), ('shares', shares)))
        listed += sum(r['value'] or 0 for r in rows[counted:])
        held += sum(r['shares'] or 0 for r in rows[counted:])
        counted = len(rows)
        off_shares = abs(held / shares - 1) if shares and not named else 1
        off_value, in_another_unit = (min(abs(listed * k / value - 1) for k in units) if value else 1
                                      for units in ((1,), (1000, 0.001)))
        long = len(rows) > 20
        # In a table with thousands of rows, some value is always about a thousandth of the sum of the ones above it.
        everything = (len(rows) > 3 and min(off_value, max(in_another_unit, off_shares / 40)) < 0.005
                      or long and off_shares < 0.005)
        dashes = r'(\s+[=_-]{3,25}){1,3}\s*' + (r'|\s{25,}[=_-]{3,}(\s+[=_-]{3,})*\s*' if long else '')
        set_apart = not named and (
            re.fullmatch(dashes, lines[number - 1]) or re.fullmatch(r'(\s*={3,})+\s*', (lines + [''])[number + 1])
            or last_row != number - 1 and re.search(r'\bTOTALS?\b', lines[number - 1]))
        if same and len(group) > 1 or everything or set_apart:
            continue  # a total
        row = {'nameOfIssuer': re.split(r'\s{2,}|\t', line.strip())[0] if named else rows[-1]['nameOfIssuer'],
               'cusip': '' if named else rows[-1]['cusip'], 'value': value, 'shares': shares, 'further': not named,
               'isOption': bool(OPTION.search(line)), 'isShares': not re.search(r'\bPRN\b', line),
               'repeated': bool(same)}  # another manager with the same numbers, or the total of one row
        rows.append(row)
        if not same:
            group = [row] if named else group + [row]
    complete = [(abs(row['value']), abs(row['value'] / row['shares'])) for row in rows if row['value'] and row['shares']]
    usual, typical = map(statistics.median, zip(*complete)) if complete else (math.inf, 1)
    for row in rows:  # 2751141500: the value and the number of shares without a space, and nothing behind them
        if row['shares'] is None and (row['value'] or 0) > 10_000 * usual:
            row['value'], row['shares'] = split_by_price(f"{row['value']:.0f}", typical) or (row['value'], None)
    # Some totals are wrong, or some rows were not read. But the last position of a long table is not half as large as
    # all others together.
    if len(rows) > 20 and rows[-1]['further'] and all(
            sum(r[key] or 0 for r in rows[:-1]) < 2 * (rows[-1][key] or 0) for key in ('value', 'shares')):
        rows.pop()
    coded = {row['nameOfIssuer'] for row in rows if len(row['cusip']) == 9}
    for row in rows:
        row['doubtful'] = len(row['cusip']) < 9 and row['nameOfIssuer'] in coded
    complete_codes(rows, width)
    total = stated_total(text)
    rows = [r for r in rows if not (total and r['value'] == total and (r['further'] or not r['cusip']))]

    def off(rows, key='value'):
        '''How far the sum is from the total on the cover page, which can be in another unit.'''
        found = sum(r[key] or 0 for r in rows)
        return min(abs(found / total / k - 1) for k in (1, 1000, 0.001)) if total and found else 1

    def most(found):
        found = list(found)
        return 2 * sum(found) > len(found)
    corrected = use_prices(rows)
    once = [r for r in rows if not r.get('repeated')]
    headings = None if first_line is None else shares_first(lines[max(0, first_line - 12):first_line])
    # A few funds name the columns in the wrong order, state the sum of the wrong column on the cover
    # page, or repeat the value as voting rights: one of these alone does not decide.
    if corrected:
        pass
    elif min(off(rows), off(once)) > 0.03 and (
            off(once, 'shares') < 0.01 and (headings is not False or most(confirmed(r, 'value') for r in rows))
            or not most(map(confirmed, rows)) and (
                headings or headings is None and most(bool(r.get('sharesFirst')) for r in rows))):
        for row in rows:
            row['value'], row['shares'] = row['shares'], row['value']
    elif not most(bool(r.get('sharesFirst')) for r in rows):
        # 2,816,664 X 123 2,816,664: the value is missing, and this is the number of shares.
        doubtful = [r for r in rows if r.get('sharesFirst') and not confirmed(r)]
        by_votes = [r for r in doubtful if confirmed(r, 'value')] if most(map(confirmed, rows)) else []
        rest = [r for r in rows if all(r is not other for other in doubtful)]
        for row in doubtful if off(rest) < off(rows) else by_votes:
            row['value'], row['shares'] = 0.0, row['value']
    if most(map(confirmed, rows)):
        check_votes(rows)
    rows = rows if off(rows) < off(once) else once
    # Some pages, or the whole table, can stand in the filing several times. And there can be pages that list only
    # the voting rights: every tenth of these numbers looks like a code without its leading zeros.
    distinct = list({(row['cusip'], row['value'], row['shares']): row for row in rows}.values())
    rows = next((some for some in (distinct, [row for row in rows if not row['doubtful']])
                 if off(some) < 0.03 < off(rows)), rows)
    # Positions without a code or a number of shares count if the total says so. Most other lines of
    # this kind are something else.
    total = total or last_total(text)
    valued = [r for r in rows if not r.get('noValue')]
    coded = [r for r in valued if r['cusip']]
    complete = [r for r in coded if r['shares'] and r['value'] is not None]
    return next((some for some in (rows, valued, coded) if off(some) < 0.03), complete)

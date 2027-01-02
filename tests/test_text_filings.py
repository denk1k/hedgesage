import os
import sys
import textwrap
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from text_filings import check_digit, is_cusip, read_holdings  # noqa: E402

COVER = '''<SEC-HEADER>
FILED AS OF DATE: 20050214
</SEC-HEADER>
FORM 13F SUMMARY PAGE
FORM 13F INFORMATION TABLE ENTRY TOTAL:  {count}
FORM 13F INFORMATION TABLE VALUE TOTAL:  ${total} (THOUSANDS)
<TABLE>
'''


def many_rows():
    '''Name, code, value and number of shares of 24 made-up positions.'''
    codes = [f'{number:06}10' for number in range(104_729, 999_999, 37_571)]
    return [(f'COMPANY {chr(65 + i)} INC', code + check_digit(code), 1000 + 137 * i, 30_000 + 4_111 * i)
            for i, code in enumerate(codes)]


def read(table, total='0', count=3):
    '''(code, value, shares) of every position in a table.'''
    rows = read_holdings(COVER.format(total=total, count=count) + table + '\n</TABLE>')
    return [(row['cusip'], row['value'], row['shares']) for row in rows]


class TextFilingTests(unittest.TestCase):
    abbott, american_express, att = ('002824100', 308, 5363), ('025816109', 2170, 61370), ('00206R102', 1250, 44100)

    def test_codes(self):
        self.assertEqual(check_digit('00282410'), '0')
        self.assertTrue(is_cusip('00206R102'))
        self.assertTrue(is_cusip('G1151C101'))  # Accenture, incorporated abroad
        self.assertFalse(is_cusip('002824101'))

    def test_the_usual_table(self):
        self.assertEqual(read('''
NAME OF ISSUER        TITLE OF CLASS  CUSIP      (X$1000)  PRN AMT PRN CALL DSCRETN MANAGERS     SOLE  SHARED  NONE
--------------------- --------------- --------- --------- -------- --- ---- ------- --------- ------- ------- -----
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE                5,363       0     0
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE               61,370       0     0
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE               44,100       0     0
'''), [self.abbott, self.american_express, self.att])

    def test_codes_in_pieces_incomplete_or_printed_against_other_columns(self):
        expected = [self.abbott, self.american_express, self.att]
        for codes in (('002824 10 0', '025816 10 9', '00206R 10 2'), ('002824-10-0', '025816-10-9', '00206R-10-2'),
                      ('00282410', '02581610', '00206R10'), ('2824100', '25816109', '00206R102'),
                      ('002 824 100', '025 816 109', '002 06R 102'),
                      ('US0028241000', 'US0258161092', 'US00206R1023')):
            with self.subTest(codes=codes):
                self.assertEqual(read(f'''
ABBOTT LABS           COM      {codes[0]}       308    5,363 SH       SOLE          5,363
AMERICAN EXPRESS CO   COM      {codes[1]}     2,170   61,370 SH       SOLE         61,370
AT&T INC              COM      {codes[2]}     1,250   44,100 SH       SOLE         44,100
'''), expected)
        self.assertEqual(read('''
ISHARES TR            RUSSELL 2000464287655     3702    44710 SH      SOLE         44710
AMGEN INC             NOTE 0.375% 2/0031162AQ3  5384  5892500 PRN     SOLE       5892500
ABBOTT LABS           COM     002824100          308     5363 SH      SOLE          5363
'''), [('464287655', 3702, 44710), ('031162AQ3', 5384, 5892500), self.abbott])
        self.assertEqual(read('''
NASDAQ 100 TR         UNIT SER 1  631100 10 4     104    5,013 SH     SOLE          5,013
1 800 FLOWERS COM     CLASS A     68243Q 10 6     175   25,000 SH     SOLE         25,000
ABBOTT LABS           COM         002824 10 0     308    5,363 SH     SOLE          5,363
'''), [('631100104', 104, 5013), ('68243Q106', 175, 25000), self.abbott])

    def test_the_kind_of_the_security_between_the_amounts(self):
        expected = [self.abbott, self.american_express, self.att]
        for codes in (('002824100', '025816109', '00206R102'), ('00282410', '02581610', '00206R10'),
                      ('282410', '2581610', '00206R10'), ('2824100', '25816109', '00206R102')):
            with self.subTest(codes=codes):
                self.assertEqual(read(f'''
ABBOTT LABS\tCOM\t{codes[0]}\t308\tSHRS\t5363\tSOLE\tNONE\tX
AMERICAN EXPRESS CO\tCOM\t{codes[1]}\t2170\tSHRS\t61370\tSOLE\tNONE\tX
AT&T INC\tCOM\t{codes[2]}\t1250\tSHRS\t44100\tSOLE\tNONE\tX
'''), expected)
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100         308     5,363(SH)   (SOLE)           5,363(SOLE)
AMERICAN EXPRESS CO   COM             025816109       2,170    61,370(SH)   (SOLE)          61,370(SOLE)
AT&T INC              COM             00206R102      1,250m    44,100  SH    SOLE           44,100
'''), expected)

    def test_amounts_printed_without_a_space_between_them(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       3085,363 SH       SOLE        5,363
AMERICAN EXPRESS CO   COM             025816109     2,17061,370 SH       SOLE       61,370
AT&T INC              COM             00206R102     1,25044,100 SH       SOLE       44,100
'''), [self.abbott, self.american_express, self.att])

    def test_a_value_cut_off_at_the_edge_of_its_column(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE      5,363
AMERICAN EXPRESS CO   COM             025816109     2,17   61,370 SH       SOLE      61,370
'''), [self.abbott, self.american_express])

    def test_the_number_of_shares_cut_off_at_the_edge_of_its_column(self):
        self.assertEqual(read('''
ABBOTT LABS           00282410     308.04     5,36SH DEFINE2         5,363     0     0
                      00282410 847,924.76 12,188,08SH DEFINE4       401,946     0    11,786,135
AMERICAN EXPRESS CO   02581610   2,170.51    61,370SH DEFINE2        61,370     0     0
AT&T INC              00206R10   1,250.00    44,10SH DEFINE2        44,100     0     0
'''), [('002824100', 308.04, 5360), ('002824100', 847924.76, 12188080), ('025816109', 2170.51, 61370), self.att])

    def test_bonds_marked_with_another_word(self):
        rows = read_holdings(COVER.format(total='34,113', count=2) + '''
ADVANCED MICRO DEVICES   BC      007903AL1 $33,805.20  32,505,00  PRIN    DEFINED   4    32,505,000     0
ABBOTT LABS              COM     002824100    $308.00      5,363    SH    DEFINED   4         5,363     0
</TABLE>''')
        self.assertEqual([(row['cusip'], row['value'], row['shares'], row['isShares']) for row in rows],
                         [('007903AL1', 33805.2, 32505000, False), (*self.abbott, True)])

    def test_codes_of_eight_characters_with_the_value_directly_behind_them(self):
        self.assertEqual(read('''
ABBOTT LABS           00282410     308.04     5,363SH DEFINE2         5,363     0     0
AMERICAN EXPRESS GROUP02581610 340,927.09 6,839,059SH DEFINE2     2,477,150     0  4,361,909
AMERICAN EXPRESS GROUP02581610340,927.09 6,839,059SH DEFINE2      2,477,150     0  4,361,909
                      025816101,978,256.46  31,134,033SH DEFINE4    999,766     0 30,134,267
                      31340030 1,070,338.4  19,596,09SH DEFINE4     423,000     0 19,173,093
                      313400301,070,338.419,596,09SH DEFINE4        423,000     0 19,173,093
'''), [('002824100', 308.04, 5363), ('025816109', 340927.09, 6839059), ('025816109', 340927.09, 6839059),
       ('025816109', 1978256.46, 31134033), ('313400301', 1070338.4, 19596090), ('313400301', 1070338.4, 19596090)])

    def test_the_number_of_shares_in_the_next_line(self):
        self.assertEqual(read('''
ABBOTT LABS                   COM   00282410       308
5,363SH     DEFINED01              5,363      0   0
AMERICAN EXPRESS CO           COM   02581610     2,170
61,370SH     DEFINED01            61,370      0   0
AT&T INC                      COM   00206R10     1,250
44,100SH     DEFINED01            44,100      0   0
'''), [self.abbott, self.american_express, self.att])

    def test_codes_broken_over_two_lines(self):
        self.assertEqual(read('''
                                                     002824
Abbott Laboratories                      Com          100       308      5363               Sole               X
- ----------------------------------------------------------------------------------------------------------------
                                        Unit         025816
American Express                       Ser 1          109      2170     61370               Sole               X
                                                     00206R
AT&T Inc                                 Com          102      1250     44100               Sole               X
'''), [self.abbott, self.american_express, self.att])
        self.assertEqual(read('''
HUNTINGTON GROWTH FUND          SOLE                  299251
HUNTINGTON GROWTH FUND          SOLE    39            165
'''), [])

    def test_the_kind_of_discretion_between_the_two_amounts(self):
        self.assertEqual(read('''
ABBOTT LABORATORIES CMN               COMMON    2824100              308   Sole       5363
None      Sole
AMERICAN EXPRESS CO CMN               COMMON    25816109        2170.437   Sole      61370
None      Sole
AT&T INC CMN                          COMMON    00206R102           1250   Sole      44100
None      Sole
'''), [self.abbott, ('025816109', 2170.437, 61370), self.att])

    def test_one_column_below_the_other(self):
        columns = [['ABBOTT LABS', 'AMERICAN EXPRESS CO', 'AT&T INC'], ['COM'] * 3,
                   ['002824100', '025816109', '00206R102'], ['308', '2,170', '1,250'], ['5,363', '61,370', '44,100']]
        self.assertEqual(read('\n'.join('\n'.join(column) for column in columns)),
                         [self.abbott, self.american_express, self.att])

    def test_the_same_security_on_further_lines(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 SH       DEFINED 1    5,363
                                                      100    1,741 SH       DEFINED 2    1,741
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE        61,370
TOTAL                                               2,578   68,474
'''), [self.abbott, ('002824100', 100, 1741), self.american_express])

    def test_totals_and_rows_with_the_same_numbers(self):
        table = '''
ABBOTT LABS           COM             002824100       308    5,363 SH       DEFINED 1    5,363
                                                      308    5,363 SH       DEFINED 2    5,363
                                                 --------- --------
                                                      617   10,726
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE        61,370
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE        44,100
'''
        # The second row can be another manager with the same numbers or the total of the first one.
        self.assertEqual(read(table, total='4,036'), [self.abbott, self.abbott, self.american_express, self.att])
        self.assertEqual(read(table, total='3,728'), [self.abbott, self.american_express, self.att])
        self.assertEqual(read(table), [self.abbott, self.american_express, self.att])

    def test_lines_with_numbers_that_are_no_positions(self):
        rows = [self.abbott, self.american_express, self.att]
        table = '''
ABBOTT LABS           COMMON          002824100        308       5,363    SH    SOLE   X
AMERICAN EXPRESS CO   COMMON          025816109      2,170      61,370    SH    SOLE   X
AT&T INC              COMMON          00206R102      1,250      44,100    SH    SOLE   X
'''
        # The total on the cover page is in dollars here, but the values are in thousands.
        aggregate = '''AGGREGATE                                        3,728,012     110,833
TOTAL
'''
        self.assertEqual(read(table + aggregate, total='3,728,000'), rows)
        headings = '''                                                  Column 4    Column 5
                                                    Market   Shares or
'''
        self.assertEqual(read(table + headings + table, total='7,456'), rows * 2)

    def test_totals_of_a_part_or_above_a_double_line(self):
        rows = [self.abbott, self.american_express, self.att]
        table = '''
ABBOTT LABS           COMMON          002824100        308       5,363    SH    SOLE   X
AMERICAN EXPRESS CO   COMMON          025816109      2,170      61,370    SH    SOLE   X
AT&T INC              COMMON          00206R102      1,250      44,100    SH    SOLE   X
'''
        self.assertEqual(read(table + '''GRAND TOTAL                                          3,728     110,833
                                                     3,420     105,470
''', total='3,728'), rows)
        self.assertEqual(read(table + '''                                                     3,128     113,728
                                                    =======     =======
''', total='0'), rows)

    def test_numbers_in_front_of_the_code(self):
        rows = read_holdings(COVER.format(total='26,387', count=6) + '''
ABBOTT LABS               COM              002824100       308    5,363   SH   SOLE     5,363
COMVERSE TECHNOLOGY INC   COM PAR
                          $0.10            205862402     2,304   94,228   SH   SOLE    94,228
ISHARES TR                RUSSELL
                          2000             464287655     8,166  127,000   SH   SOLE   127,000
RYDEX ETF TRUST           S&P 500 2X ETF   78355W783     2,576   79,191   SH   SOLE    79,191
NASDAQ - 100 SHARES       COM              73935A104     5,531  130,900   SH   SOLE   130,900
PIMCO TOTAL RETURN FUND - D  COM           693391674     7,502  271,380   SH   SOLE   271,380
</TABLE>''')
        self.assertEqual([(row['nameOfIssuer'], row['cusip'], row['value'], row['shares']) for row in rows], [
            ('ABBOTT LABS', *self.abbott), ('COMVERSE TECHNOLOGY INC', '205862402', 2304, 94228),
            ('ISHARES TR', '464287655', 8166, 127000), ('RYDEX ETF TRUST', '78355W783', 2576, 79191),
            ('NASDAQ - 100 SHARES', '73935A104', 5531, 130900),
            ('PIMCO TOTAL RETURN FUND - D', '693391674', 7502, 271380)])

    def test_marks_or_values_right_behind_the_codes(self):
        self.assertEqual(read('''
ABBOTT LABS               COM      002824100         308        5,363  SH      SOLE
BERKSHIRE HATHAWAY INC.   CLASS B  084670108(A)   53,344       23,193  SH      SOLE
ALCAN INC                 EQUITY   013716105-US    7,512      160,000  SH      SOLE
CMGI INC*OLD              COMMON   125750307*OL   388.00       43,700  SH      DEFINED
ADVANCED MICRO DEVICES    BC       007903AL1$34,173.63     35,005,000  PRN     DEFINED
'''), [self.abbott, ('084670108', 53344, 23193), ('013716105', 7512, 160000), ('125750307', 388, 43700),
       ('007903AL1', 34173.63, 35005000)])

    def test_values_that_look_like_codes(self):
        self.assertTrue(is_cusip('559806500') and is_cusip('002971950') and is_cusip('000666057'))
        self.assertEqual(read('''
ABBOTT LABS                  00282410       30800000     5,363
AMERICAN EXPRESS CO          02581610      217000000    61,370
CHESAPEAKE ENERGY CORP COM   16516710      559806500   197,742
'''), [('002824100', 30800000, 5363), ('025816109', 217000000, 61370), ('165167107', 559806500, 197742)])
        self.assertEqual(read('''
ABBOTT LABS                  002824100     559806500    50.00   11,196,130  SH
AMERICAN EXPRESS CO          025816 10 9   559806500    50.00   11,196,130  SH
AT&T INC                     00206R102       1250000    25.00       50,000  SH
'''), [('002824100', 559806500, 11196130), ('025816109', 559806500, 11196130), ('00206R102', 1250000, 50000)])
        self.assertFalse(is_cusip('006143700'))  # a number of the fund itself in front of the code
        self.assertEqual(read('''
ALLERGAN INC    COMMON   006143700  018490102   10,554.31   163,253   SH   SHARED  01   163253
ABBOTT LABS     COMMON   002824100  002824100         308     5,363   SH   SHARED  01     5363
'''), [('018490102', 10554.31, 163253), self.abbott])
        self.assertTrue(is_cusip('321276313'))  # the number of a manager, 32, and 1,276,313 voting rights
        self.assertEqual(read('''
VODAFONE GROUP PLC    ADR      92857T107   20,118     362,300   SH    X        X       1     362300
                                           70,915   1,276,313   SH    X               321276313
                                            6,590     118,606   SH    X        X      39     118606
'''), [('92857T107', 20118, 362300), ('92857T107', 70915, 1276313), ('92857T107', 6590, 118606)])
        votes = '''
ABBOTT LABS                                       002824100      308     5,363
AMERICAN EXPRESS CO                               025816109    2,170    61,370
AT&T INC                                          00206R102    1,250    44,100
</TABLE>
<TABLE>
NAME OF ISSUER             DISCRETION  MANAGERS        SOLE   SHARED      NONE
ABBOTT LABS                      SOLE               2971950   312200    646300
AMERICAN EXPRESS CO                                  666057    14900     18000
'''
        self.assertEqual(read(votes, total='3,728'), [self.abbott, self.american_express, self.att])
        self.assertEqual(read(votes[:votes.index('AMERICAN EXPRESS CO           '
                                                 '                       666057')]),
                         [self.abbott, self.american_express, self.att])

    def test_a_table_that_stands_in_the_filing_twice(self):
        table = '''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE        5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE       61,370
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE       44,100
'''
        rows = [self.abbott, self.american_express, self.att]
        self.assertEqual(read(table * 2, total='3,728'), rows)
        self.assertEqual(read(table * 2, total='7,456'), rows * 2)

    def test_the_kind_of_the_record_in_front_of_the_name(self):
        columns = '{}  COM             002824100       308    5,363 SH       SOLE        5,363\n'
        for names in ('D ABBOTT LABS', 'D\tABBOTT LABS'), ('D R HORTON INC', 'ABBOTT LABS'):
            with self.subTest(names=names):
                rows = read_holdings(COVER.format(total=0, count=8) + ''.join(map(columns.format, names)) * 4)
                self.assertEqual({row['nameOfIssuer'] for row in rows},
                                 {'ABBOTT LABS', names[0]} if 'ABBOTT LABS' in names else {'ABBOTT LABS'})

    def test_totals_without_a_word_in_front_of_them(self):
        rows = many_rows()
        lines = [f'{name:<22}COM     {code}  {value:>12,} {shares:>12,} SH  SOLE  {shares:>12,}'
                 for name, code, value, shares in rows]
        value, shares = (sum(row[i] for row in rows) for i in (2, 3))
        for dashes, off in ('', 0), (f"{'-' * 12:>50} {'-' * 12:>12}", 0), (f"{'':38}{'-' * 27}", 5000):
            with self.subTest(dashes=dashes):
                total = f'{value + off:>50,} {shares:>12,}     {shares:>18,}'
                self.assertEqual(read('\n'.join([*lines, dashes, total])), [row[1:] for row in rows])

    def test_running_text(self):
        rows = many_rows()
        for position in ('{} {} {:,} {:,}SH SOLE {:,}', '{} {} {} {} SH SOLE {} 0'):
            text = ' '.join(position.format(*row, row[3]) for row in rows)
            for width in (60, 72):
                with self.subTest(position=position, width=width):
                    self.assertEqual(read('\n'.join(textwrap.wrap(text, width))), [row[1:] for row in rows])

    def test_values_in_dollars_and_again_in_thousands(self):
        rows = many_rows()
        for space in ' ', '':
            with self.subTest(space=space):
                self.assertEqual(read('\n'.join(
                    f'{name} COM {code} {value * 1000 - 311:,} {value:,}{space}{shares:,}SH SOLE {shares:,}'
                    for name, code, value, shares in rows)), [row[1:] for row in rows])

    def test_the_voting_rights_show_which_amount_is_the_number_of_shares(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100     5,363      308 SH       SOLE             5,363     0     0
AMERICAN EXPRESS CO   COM             025816109     2,170    1,370 SH       SOLE            61,370     0     0
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE            40,000 4,100     0
AMGEN INC             COM             031162100     1,917   29,890 SH       SOLE            29,890     0     0
PFIZER INC            COM             717081103     3,702   98,300 SH       SOLE            98,300     0     0
'''), [self.abbott, self.american_express, self.att, ('031162100', 1917, 29890), ('717081103', 3702, 98300)])
        # Unless the fund has repeated the value there by mistake.
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE               308     0     0
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE             2,170     0     0
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE            44,100     0     0
'''), [self.abbott, self.american_express, self.att])

    def test_shares_before_the_value(self):
        self.assertEqual(read('''
NAME OF ISSUER        CUSIP        SHARES      MARKET VALUE
ABBOTT LABS           002824100     5,363               308   SOLE
AMERICAN EXPRESS CO   025816109    61,370             2,170   SOLE
AT&T INC              00206R102    44,100             1,250   SOLE
'''), [self.abbott, self.american_express, self.att])
        # The headings can be wrong: here the voting rights and the total on the cover page say so.
        self.assertEqual(read('''
NAME OF ISSUER        CUSIP      VALUE X1000   NUMBER OF SHARES
ABBOTT LABS           002824100     5,363               308   SOLE    5,363
AMERICAN EXPRESS CO   025816109    61,370             2,170   SOLE   61,370
AT&T INC              00206R102    44,100             1,250   SOLE   44,100
''', total='3,728'), [self.abbott, self.american_express, self.att])
        # And so can the total: here it is the number of shares.
        self.assertEqual(read('''
NAME OF ISSUER        CUSIP      VALUE X1000   NUMBER OF SHARES
ABBOTT LABS           002824100       308             5,363   SOLE    5,363
AMERICAN EXPRESS CO   025816109     2,170            61,370   SOLE   61,370
AT&T INC              00206R102     1,250            44,100   SOLE   44,100
''', total='110,833'), [self.abbott, self.american_express, self.att])

    def test_comma_separated_and_html_tables(self):
        expected = [self.abbott, self.american_express, self.att]
        self.assertEqual(read('''
"ABBOTT LABS","COM",002824100,308,"5,363",SH,,SOLE,,"5,363"
"AMERICAN EXPRESS CO","COM",025816109,"2,170","61,370",SH,,SOLE,,"61,370"
"AT&T INC","COM",00206R102,"1,250","44,100",SH,,SOLE,,"44,100"
'''), expected)
        cells = [('ABBOTT LABS', '002824100', '308', '5,363'), ('AMERICAN EXPRESS CO', '025816109', '2,170', '61,370'),
                 ('AT&amp;T INC', '00206R102', '1,250', '44,100')]
        self.assertEqual(read(''.join(
            '<tr>' + ''.join(f'<td><font size="1">{cell}</font></td>\n' for cell in row) + '<td>SH</td></tr>'
            for row in cells)), expected)

    def test_a_plain_table_below_a_cover_page_in_html(self):
        rows = read_holdings('''<TABLE><TR><TD>FORM 13F INFORMATION TABLE VALUE TOTAL:</TD>
<TD>$3,728 (THOUSANDS)</TD></TR></TABLE>
<PRE>
NAME OF ISSUER        TITLE OF CLASS  CUSIP      (X$1000)  PRN AMT PRN CALL DSCRETN
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE
</PRE>''')
        self.assertEqual([(row['cusip'], row['value'], row['shares']) for row in rows],
                         [self.abbott, self.american_express, self.att])
        self.assertEqual([row['isOption'] for row in rows], [False] * 3)

    def test_options(self):
        rows = read_holdings(COVER.format(total=0, count=4) + '''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE      5,363
ABBOTT LABS           PUT             002824950       308    5,363 SH  PUT  SOLE      5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH CALL  SOLE     61,370
AT&T INC              OPTION          00206R102     1,250   44,100 SH  P    SOLE     44,100
CALPINE CORP          COM             131347106       908  550,000 SH  P
MERCURY COMPUTER SYS  COM             589378108     3,978  160,410 SH
''')
        self.assertEqual([row['isOption'] for row in rows], [False, True, True, True, True, False])

    def test_the_total_on_the_cover_decides_about_incomplete_positions(self):
        table = '''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE      5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE     61,370
PRIVATE COMPANY       COM             N/A           1,250   44,100 SH       SOLE     44,100
AT&T INC              COM             00206R102     5,000
'''
        self.assertEqual(read(table, total='8,728'), [
            self.abbott, self.american_express, ('', 1250, 44100), ('00206R102', 5000, None)])
        self.assertEqual(read(table, total='2,478'), [self.abbott, self.american_express])

    def test_a_position_without_a_value_is_left_out(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE      5,363
YRC WORLDWIDE INC     NOTE            984249AB8            10,701,705 PRN   SOLE     10,701,705   0   0
''', total='308'), [self.abbott])

    def test_codes_that_a_spreadsheet_took_for_numbers(self):
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 X   123    5,363
TARGET CORP           COM           8.7612E+110    29,847  548,556 X   123  548,556
'''), [self.abbott, ('8.7612E+110', 29847, 548556)])

        # The same in a report without the check digits. This code is as long as the others.
        self.assertEqual(read('''
ABBOTT LABS           COM             00282410        308    5,363 X   123    5,363
AMERICAN EXPRESS CO   COM             02581610      2,170   61,370 X   123   61,370
TARGET CORP           COM             8.8E+110     29,847  548,556 X   123  548,556
'''), [self.abbott, self.american_express, ('8.8E+110', 29847, 548556)])

    def test_a_column_with_the_prices(self):
        for table in ('''
ABBOTT LABS           COM             002824100       308   57.43    5,363            SOLE
AMERICAN EXPRESS CO   COM             025816109     2,170   35.36   61,370            SOLE
AMERICAN EXPRESS CO   COM             025816902       354    3.54    1,000     CALL   SOLE
AT&T INC              COM             00206R102     1,250   28.34   44,100            SOLE
''', '''
ABBOTT LABS           COM             002824100     5,363 USD   57.43       308
AMERICAN EXPRESS CO   COM             025816109    61,370 USD   35.36     2,170
AT&T INC              COM             00206R102    44,100 USD   28.34     1,250
''', '''
ABBOTT LABS           COM             002824100       308        5,363   57.4300      YES
AMERICAN EXPRESS CO   COM             025816109     2,170       61,370   35.3600      YES
AT&T INC              COM             00206R102     1,250       44,100   28.3400      YES
'''):
            with self.subTest(table=table):
                found = [row for row in read(table) if row[0] != '025816902']
                self.assertEqual(found, [self.abbott, self.american_express, self.att])

    def test_codes_without_their_leading_zeros(self):
        # The voting rights of Abbott look like the code 001000007 without its zeros.
        self.assertEqual(read('''
ABBOTT LABS           COM               2824100       308  1000007        SOLE   1000007
AMERICAN EXPRESS CO   COM              25816109     2,170   61,370        SOLE    61,370
AT&T INC              COM             00206R102     1,250   44,100        SOLE    44,100
'''), [('002824100', 308, 1000007), self.american_express, self.att])

    def test_codes_with_a_zero_in_front_of_the_check_digit(self):
        codes = [f'{number:06}10' for number in range(104_729, 999_999, 7_919)]
        self.assertEqual(read('\n'.join(
            f'COMPANY {code}        COM             {code}0{check_digit(code)}     1,308   {code[:2]},363 SH   SOLE'
            for code in codes)), [(code + check_digit(code), 1308, int(code[:2]) * 1000 + 363) for code in codes])

    def test_numbers_and_names_that_look_like_codes(self):
        self.assertTrue(is_cusip('344415500') and is_cusip('372052290'))
        # Part of the voting rights, behind a value and a face value without a space between them.
        self.assertEqual(read('''
ABBOTT LABS           COM             00282410        308     5363 SH    SHARED       5363
AMERICAN EXPRESS CO   COM             02581610       2170    61370 SH    SHARED      61370
TYCO INTL LTD NEW     NOTE 11/1       902124AC  188829281415500 PRN    SHARED  344415500 98000000 35000000
'''), [self.abbott, self.american_express, ('902124AC0', 188829, 281415500)])
        # The name of a fund in a table of the voting rights, and the address and the date below the signature.
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363 SH    SOLE
ISHARES TR            RUSSELL1000VAL  464287598    22,654  349,235 SH    SOLE

ABBOTT LABS                                         5,363               --
ISHARES TR RUSSELL1000VAL                         348,470              765

NASHVILLE, TN  37205-2290
MAY 12, 2009
'''), [self.abbott, ('464287598', 22654, 349235)])
        # A code in front of a title that starts like the unit of a number.
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363             5,363
BRANDYWINE REALTY     105368203 SH BEN
                                INT NEW             3,647  299,155           299,155
'''), [self.abbott, ('105368203', 3647, 299155)])

    def test_lines_of_totals_and_voting_rights(self):
        self.assertTrue(is_cusip('016217796') and is_cusip('017168527'))
        self.assertEqual(read('''
ABBOTT LABS           COM             002824100       308    5,363    5,363
WALGREEN CO           COM             931422109   16217796   397495   397495
VALE S A ADR REPSTG PFD               919120000  476598309.5  17168527  17,168,527      3   17,168,527
   COLUMN TOTALS                      16217796   397495   397495   390795
'''), [self.abbott, ('931422109', 16217796, 397495), ('919120000', 476598309.5, 17168527)])

    def test_codes_of_eight_characters_between_the_title_and_the_value(self):
        self.assertEqual(read('''
ABBOTT LABS                 COMMON  00282410102851        2428020SOLE             2202119 0       225901
ABN AMRO CAP FDG TR         PFD GTD 00372Q20197            812140SOLE             658000  0       154140
ACCENTURE LTD BERMUD        CLASS A G1150G1171779         2653566SOLE             2644766 0       8800
ALVARION LTD                COMMON SM0861T101057            81700SOLE             81700   0       0
BP                          SPONSOREO05562210277489       4823381SOLE             4823381 0       0
BRASKEM S.A.                ADR(1000105532101985            60000SOLE             60000   0       0
'''), [('002824100', 102851, 2428020), ('00372Q201', 197, 812140), ('G1150G111', 71779, 2653566),
       ('M0861T100', 1057, 81700), ('055622104', 277489, 4823381), ('105532105', 1985, 60000)])

    def test_a_missing_value_in_front_of_the_number_of_shares(self):
        table = '''
ABBOTT LABS           COM             002824100       308    5,363 X   123    5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 X   123   40,120   1,250   20,000
ALTIRIS INC           COM             02148M100             61,340 X   123   41,090     250   20,000
AT&T INC              COM             00206R102     1,250   44,100 X   123   24,100           20,000
'''
        for total in ('3,728', '0'):  # the voting rights show it, even without a total
            with self.subTest(total=total):
                self.assertEqual(read(table, total=total), [
                    self.abbott, self.american_express, ('02148M100', 0, 61340), self.att])

    def test_the_codes_of_calls_and_puts_with_one_letter(self):
        rows = read_holdings(COVER.format(total='5,898', count=4) + '''
AMERICAN EXPRESS CO   C               025816909     2,170   61,370 SH    SOLE   61,370
AT&T INC              P               00206R952     1,250   44,100 SH    SOLE   44,100
AT&T INC              P               00206R201     1,250   44,100 SH    SOLE   44,100
ABBOTT LABS           C               002824100       308    5,363 SH    SOLE    5,363
</TABLE>''')
        self.assertEqual([row['isOption'] for row in rows], [True, True, False, False])

    def test_an_option_marked_in_the_next_line(self):
        rows = read_holdings(COVER.format(total='3,728', count=3) + '''
ABBOTT LABS           COM             002824100       308    5,363 SH    SOLE    5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH    SOLE   61,370
                                                                   C
AT&T INC              COM             00206R102     1,250   44,100 SH    SOLE   44,100
</TABLE>
<TABLE>
                                                                  PUT/
                                                                  CALL
AMGEN INC             COM             031162100     1,917   29,890 SH    SOLE   29,890
''')
        self.assertEqual([row['isOption'] for row in rows], [False, True, False, False])
        rows = read_holdings(COVER.format(total='2,478', count=2) + '''
AMERICAN EXPRESS CO

025816109
2170
61370
 P
ABBOTT LABS

002824100
308
5363
''')
        self.assertEqual([(row['nameOfIssuer'], row['cusip'], row['isOption']) for row in rows],
                         [('AMERICAN EXPRESS CO', '025816109', True), ('ABBOTT LABS', '002824100', False)])

    def test_one_cell_per_line(self):
        rows = read_holdings(COVER.format(total='6,145', count=5) + '\n'.join('''
<TABLE>|ABBOTT LABS|002824100|308|5,363|SH|SOLE|X
ABBOTT LABS|COM|002824100|500|87|SH|PUT|SOLE|X
AMERICAN EXPRESS CO|CALL|025816109|2,170|613|SH|SOLE
AMGEN INC 0.125% 02/01/11|031162AN0|1,917|2,000,000|PRN|SOLE
A T & T|CALL|001957109|1,250|44,100|SH|SOLE
'''.replace('|', '\n\n').split('\n')))
        self.assertEqual([(row['nameOfIssuer'], row['value'], row['isOption'], row['isShares']) for row in rows], [
            ('ABBOTT LABS', 308, False, True), ('ABBOTT LABS', 500, True, True),
            ('AMERICAN EXPRESS CO', 2170, True, True), ('AMGEN INC 0.125% 02/01/11', 1917, False, False),
            ('A T & T', 1250, True, True)])

    def test_the_rest_of_a_row_in_the_next_line(self):
        rows = read_holdings(COVER.format(total='46,772', count=3) + '''
BROOKFIELD HOMES CORP    COM      112723101    $21,851    775,973 SH       SOLE       775,973
                                  205944101
CON-WAY INC              COM                   $19,788    441,500 SH       SOLE       441,500
QLOGIC CORP              COM      747277101
                                                $5,133    300,000 SH PUT   SOLE       300,000
''')
        self.assertEqual([(row['nameOfIssuer'], row['cusip'], row['value'], row['isOption']) for row in rows], [
            ('BROOKFIELD HOMES CORP', '112723101', 21851, False), ('CON-WAY INC', '205944101', 19788, False),
            ('QLOGIC CORP', '747277101', 5133, True)])

    def test_the_next_line_is_another_security(self):
        # The codes of the options do not exist, and the numbers of shares stand in another table.
        rows = read_holdings(COVER.format(total='10,016', count=2) + '''
PIER 1 IMPORTS INC                 COMMON         720279108               $1,093
PHOTOTRONICS INC                    CALL          719405902               $1,992
BOEING CO                          COMMON         097023105               $8,923
NASDAQ 100 (QQQ) DEC 42 CALLS      COMMON         6311009LP                   $8
''')
        self.assertEqual([(row['nameOfIssuer'], row['value'], row['shares'], row['isOption']) for row in rows], [
            ('PIER 1 IMPORTS INC', 1093, None, False), ('BOEING CO', 8923, None, False)])

    def test_names_first_and_amounts_further_down(self):
        rows = read_holdings(COVER.format(total='5,693', count=4) + '''
PACIFIC SUNWEAR OF CALIFORNIA INC        COMMON        694873100      $1,405
ESTEE LAUDER COMPANIES INC  -            COMMON        518439104      $1,203
PHOTOTRONICS INC                          CALL         719405902      $1,992
PIER 1 IMPORTS INC                       COMMON        720279108      $1,093
<PAGE>
PACIFIC SUNWEAR OF CALIFORNIA INC         66,600          SH
ESTEE LAUDER COMPANIES INC  -             40,000          SH
PHOTOTRONICS INC                         100,000         PRN          CALL
PIER 1 IMPORTS INC                        50,000          SH
<PAGE>
PACIFIC SUNWEAR OF CALIFORNIA INC          SOLE         66,600           0
ESTEE LAUDER COMPANIES INC  -              SOLE         40,000           0
PHOTOTRONICS INC                           SOLE
PIER 1 IMPORTS INC                         SOLE         50,000           0
''')
        self.assertEqual([(row['nameOfIssuer'], row['value'], row['shares'], row['isOption']) for row in rows], [
            ('PACIFIC SUNWEAR OF CALIFORNIA INC', 1405, 66600, False), ('ESTEE LAUDER COMPANIES INC', 1203, 40000, False),
            ('PHOTOTRONICS INC', 1992, 100000, True), ('PIER 1 IMPORTS INC', 1093, 50000, False)])

    def test_codes_first_and_amounts_further_down(self):
        rows = read_holdings(COVER.format(total='129,122,980', count=3) + '''
     1.     6.
WADDELL & REED FINANCIAL              COM                      930059100
- -----------------------------------------------------------------------
WASTE MANAGEMENT INC                  COM                      94106L109
- -----------------------------------------------------------------------
WESTCORP                              COM                      957907108
<PAGE>
ITEM 4: FAIR      SHARES OR             INVESTMENT
MARKET VALUE      PRINCIPAL             DISCRETION
     4,728,656          97,750                          X
   104,561,324       1,663,400                          X
    19,833,000         300,500                          X
''')
        self.assertEqual([(row['cusip'], row['value'], row['shares']) for row in rows], [
            ('930059100', 4728656, 97750), ('94106L109', 104561324, 1663400), ('957907108', 19833000, 300500)])

    def test_names_first_and_some_of_them_on_two_lines_further_down(self):
        self.assertEqual(read('''
AMERICAN INTL GROUP                                                      CONVERTIBLE BONDS             026874AN7
ANALOG DEVICES INC SUB NT CONV4.750% 10/01/2005 DD 10/02/00              CONVERTIBLE BONDS             032654AD7
APPLE COMPUTER INC6.500% 02/15/2004                                      CORPORATE BONDS               037833AA8
APPLE COMPUTER INC6.500% 02/15/2004                                      CORPORATE BONDS               037833AA8
EXTREME NETWORKS CVT 144A3.500% 12/01/2006 DD 12/05/01                   CONVERTIBLE BONDS             30226DAA4
ARTESYN TECHNOLOGIES INC                                                 COMMON STOCK                  043127109
<PAGE>
AMERICAN INTL GROUP                                     669     700000     PRN           SOLE                 700000
ANALOG DEVICES INC SUB NT CONV4.750% 10/01/2005
 DD 10/02/00                                       10925000   10750000     PRN           SOLE               10750000
APPLE COMPUTER INC6.500% 02/15/2004                    9264    9105000     PRN           SOLE                9105000
APPLE COMPUTER INC6.500% 02/15/2004                    1018    1000000     PRN           SOLE                1000000
 2
EXTREME NETWORKS CVT 144A3.500% 12/01/2006
 DD 12/05/01                                            583     650000     PRN           SOLE                 650000
ARTESYN TECHNOLOGIES INC                                144      20000     SH            SOLE                  20000
ABBOTT LABS                             002824100       308       5363     SH            SOLE                   5363
TOTAL                                              10937286
'''), [('026874AN7', 669, 700000), ('032654AD7', 10925000, 10750000), ('037833AA8', 9264, 9105000),
       ('037833AA8', 1018, 1000000), ('30226DAA4', 583, 650000), ('043127109', 144, 20000), self.abbott])

    def test_codes_without_amounts_in_front_of_a_complete_table(self):
        table = '''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE                5,363
                                                      100    1,741 SH       OTHER    1          1,741
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH       SOLE               61,370
                                                       71    2,008 SH       OTHER    1          2,008
AT&T INC              COM             00206R102     1,250   44,100 SH       SOLE               44,100
                                                       28      988 SH       OTHER    1            988
'''
        expected = [self.abbott, ('002824100', 100, 1741), self.american_express, ('025816109', 71, 2008),
                    self.att, ('00206R102', 28, 988)]
        for front, rest in (('''
FIRST CAPITAL MANAGEMENT LLC          133456789
SECOND CAPITAL MANAGEMENT LLC         133456790
THIRD CAPITAL MANAGEMENT LLC          133456791
''', []), ('''
ABBOTT LABS           COM             002824100
AMERICAN EXPRESS CO   COM             025816109
AT&T INC              COM             00206R102
''', [('594918104', 98, 3700)])):
            with self.subTest(front=front):
                last = 'MICROSOFT CORP        COM             594918104        98    3,700 SH       SOLE                3,700\n'
                self.assertEqual(read(front + table + (last if rest else '')), expected + rest)

    def test_numbers_with_a_gap_or_a_point_in_the_wrong_place(self):
        self.assertEqual(read('''
PERFUMANIA HLDGS INC         COM NEW          71376C100      603        83,690  SH       SOLE       NONE      83,690
QKL STORES INC               COM              74732Y105    9,188    1 ,597,990  SH       SOLE       NONE   1,597,990
CBT GROUP PUBLIC LIMITED     ADR              124853300   32,201     1.951,577  SH       SHARED
RICHFOOD HLDGS INC           WT EXP  030403   763408119   2.00E-04      366000  SH       DEFINED
DELTA AIR LINES INC DEL      BOND             247361702        140  ,000,000     RN      SOLE      2,000,000
'''), [('71376C100', 603, 83690), ('74732Y105', 9188, 1597990), ('124853300', 32201, 1951577),
      ('763408119', 0.0002, 366000), ('247361702', 140, 2000000)])

    def test_the_number_of_shares_in_front_of_the_code(self):
        self.assertEqual(read('''
    DATE         QUANTITY   SYMBOL       CUSIP        SECURITY                       MARKET VALUE   AUTHORITY
3/26/03           500000    AMD.N        007903107    ADVANCED MICRO DEVICES INC        3090000       SOLE
3/28/03           400000    BRCM.O       111320107    BROADCOM CORP - CL A              4940000       SOLE
10-30-95         170,000                 902673102    UFP TECHNOLOGIES INC               204000
                                                                                        8234000
'''), [('007903107', 3090000, 500000), ('111320107', 4940000, 400000), ('902673102', 204000, 170000)])

    def test_codes_printed_as_numbers(self):
        self.assertEqual(read('''
ANADARKO PETROLEUM CORP.\tCOMMON\t 32,511,107 \t 1,307.63 \t 28,200 \tSH\t\tSHARED\t1\t\t 28,200
CSX CORP\tCOMMON\t 126,408,103 \t 10,908.94 \t 380,500 \tSH\t\tSHARED\t1\t\t 380,500
ABBOTT LABS\tCOMMON\t002824100\t308\t5,363\tSH\t\tSHARED\t1\t\t5,363
'''), [('032511107', 1307.63, 28200), ('126408103', 10908.94, 380500), self.abbott])

    def test_call_right_behind_the_number(self):
        rows = read_holdings(COVER.format(total='168,620', count=3) + '''
MICROSOFT CORPORATION              COMMON       594918104  59,720 2,000,000CALL     SOLE                SOLE
MICROSOFT CORPORATION              COMMON       594918104  91,073 3,050,000PUT      DEFINED     01      SOLE
NAVISTAR INTL CORP NEW             COMMON       63934E108  17,827  533,300 SH       SOLE                SOLE
''')
        self.assertEqual([(row['value'], row['shares'], row['isOption']) for row in rows], [
            (59720, 2000000, True), (91073, 3050000, True), (17827, 533300, False)])

    def test_calls_and_puts_marked_with_one_letter(self):
        rows = read_holdings(COVER.format(total='168,620', count=6) + '''
NAME OF ISSUER            TITLE OF CLASS         CUSIP     (x$1000)  PRN AMT   PRN  CALL DSCRETN  MANAGERS  SOLE    SHARED
ANADARKO PETE CORP             COM               032511107    1,807      22,000 SHS       DEFINED  01         0      22,000
BLACK & DECKER CORP            COM               091797100    3,594      40,000 SHS   P   DEFINED  01         0      40,000
ABAXIS INC                     COM               002567105    1,854      80,000       C   SOLE     N/A   SOLE
INTL RECTIFIER 4.25 07/15/07 C CONV              460254AE5    2,000   2,000,000 PRN       DEFINED   1         0   2,000,000
EMBRAER S A                    SP ADR REP 4 C    29082A107    7,641     288,000 SH        SOLE            288,000
ABBOTT LABS                    COM               002824100      308       5,363 SHS  C    SHARED              5,363
''')
        self.assertEqual([(row['cusip'], row['isOption']) for row in rows], [
            ('032511107', False), ('091797100', True), ('002567105', True), ('460254AE5', False), ('29082A107', False),
            ('002824100', True)])

    def test_short_positions_in_brackets(self):
        self.assertEqual(read('''
FREMONT GENERAL CORP                       COMMON   357288109   FMT      $    368,927.00    16,900    $   21.83
FRONTIER AIRLS INC NEW                     COMMON   359065109   FRNT     $   (273,243.42)  (27,939)   $    9.78
FRONTIER OIL CORP COM STK                  COMMON   35914P105   FTO      $  3,206,505.00    72,300    $   44.35
'''), [('357288109', 368927, 16900), ('359065109', -273243.42, -27939), ('35914P105', 3206505, 72300)])

    def test_the_number_of_a_manager_behind_the_shares(self):
        self.assertEqual(read('''
AT&T CORP                      COM         001957109   $   772      40,000    1            SOLE                 40,000
GLACIER WATER SVCS INC         COM         376395109   $ 9,113   1,068,943    1            SOLE              1,068,943
NATIONAL CITY CORP             COM         635405103    39,605   2,631,689  2SH            SOLE             22,631,689
''', total='49,490'), [('001957109', 772, 40000), ('376395109', 9113, 1068943), ('635405103', 39605, 22631689)])

    def test_a_hyphen_in_the_name_is_not_a_number(self):
        self.assertEqual(read('''
852061506     SPRINT CORP PCS GROUP             COMMON STOCK         250,000    1,438           SOLE       N/A       250,000
90333E108     USEC INC                          COMMON STOCK         116,300      816           SOLE       N/A       116,300
98157D304     WORLDCOM INC - MCI GROUP          COMMON STOCK             306       44           SOLE       N/A           306
''', total='2,298'), [('852061506', 1438, 250000), ('90333E108', 816, 116300), ('98157D304', 44, 306)])

    def test_the_voting_rights_separate_numbers_without_a_space_between_them(self):
        adelphia, akamai = ('006848BH7', 47332640, 46864000), ('00971TAC5', 510, 1000000)
        stocks = [('002824100', 6264, 133805), ('806605101', 11675, 211305), ('984121103', 6523, 122220),
                  ('548661107', 6132, 101350), ('803111103', 1044, 41857)]
        agilent, echostar = ('00846UAB7', 9588, 10000000), ('278762AG4', 1815, 2000000)
        for table, expected in (('''
ADELPHIA COMM 3.25% 5/1/21   CB 006848BH74733264046864000PRN SOLE 46864000 0 0
AKAMAI TECHNOLOGIES          CB 00971TAC5     510 1000000PRN SOLE  1000000 0 0
''', [adelphia, akamai]), ('''
ABBOTT LABS       COM 0028241   6264133805 SOLE       86000       47805
SCHERING-PLOUGH   COM 8066051  11675211305 SOLE      188000       23305
XEROX CORP.       COM 9841211   6523122220 SOLE       92000       30220
LOWES COS INC.    COM 5486611   6132101350 SOLE       66000       35350
SARA LEE CORP.    COM 8031111   1044 41857 SOLE                   41857
''', stocks), ('''
AGILENT TECHNOLOGIES INC          DBCV 3.000%12/0    00846U AB  958810000000PRN SOLE9588
ECHOSTAR COMMUNICATIONS           NEW NOTE 5.750% 5/1278762 AG  1815 2000000PRN SOLE 1815
''', [agilent, echostar])):
            with self.subTest(expected=expected):
                self.assertEqual(read(table), expected)

    def test_two_numbers_without_a_space_and_nothing_behind_them(self):
        self.assertEqual(read('''
ACCREDITED HOME LENDERCOMMON  00437P107        2751141500
ADTRAN                COMMON  00738A106        1291 25000
AFFILIATED COMPUTER   COMMON  008190100         277  6052
AMERICAN HOME         COMMON  02660M108        1588 82000
AMERICAN PHARMACEUTICACOMMON  02886P109        3899115000
'''), [('00437P107', 2751, 141500), ('00738A106', 1291, 25000), ('008190100', 277, 6052),
       ('02660M108', 1588, 82000), ('02886P109', 3899, 115000)])

    def test_the_number_of_shares_first_and_the_value_below_it(self):
        self.assertEqual(read('''
ALCAN INC.CMN                       COMMON      AL      013716105                  100,000.00     SH   NA      SOLE
                                    STOCK                             3,000
ALERIS INTERNATIONAL INCCMN         COMMON      ARS     014477103                  440,000.00     SH   NA      SOLE
                                    STOCK                             9,922
SPRINT CORP-FONCMN                  COMMON      FON     852061100                1,325,000.00     SH   NA      SOLE
                                    STOCK                            33,244
TERAX ENERGY, INC. CMN              COMMON              881011207                   50,000.00     SH   NA      SOLE
''', total='48,000'), [('013716105', 3000, 100000), ('014477103', 9922, 440000), ('852061100', 33244, 1325000)])

    def test_the_value_first_and_the_number_of_shares_below_it(self):
        self.assertEqual(read('''
INTERNATIONAL GAME TECHNOLOGY   COM   459902102          90   SH   SOLE
                                                      2,000                 2,000
ABBOTT LABS                     COM   002824100         308   SH   SOLE
                                                      5,363                 5,363
'''), [('459902102', 90, 2000), self.abbott])

    def test_a_total_below_a_table_that_was_not_read_completely(self):
        table = ''.join(f'{name:26} COM   {code} {value:>9,} {shares:>11,} SH SOLE {shares:>11,}\n'
                        for name, code, value, shares in many_rows())
        rows = read(table + f"{'':36}{95_000:>16,} {5_000_000:>11,}", total='97,000', count=30)
        self.assertEqual(rows, [(code, value, shares) for _, code, value, shares in many_rows()])


if __name__ == '__main__':
    unittest.main()

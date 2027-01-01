import os
import sys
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
                      ('00282410', '02581610', '00206R10'), ('2824100', '25816109', '00206R102')):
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

    def test_options(self):
        rows = read_holdings(COVER.format(total=0, count=4) + '''
ABBOTT LABS           COM             002824100       308    5,363 SH       SOLE      5,363
ABBOTT LABS           PUT             002824950       308    5,363 SH  PUT  SOLE      5,363
AMERICAN EXPRESS CO   COM             025816109     2,170   61,370 SH CALL  SOLE     61,370
AT&T INC              OPTION          00206R102     1,250   44,100 SH  P    SOLE     44,100
''')
        self.assertEqual([row['isOption'] for row in rows], [False, True, True, True])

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


if __name__ == '__main__':
    unittest.main()

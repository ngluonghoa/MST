import unittest
from fractions import Fraction
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_mark989 import curve994,drawdown996


class MultiMarkDrawdown996Tests(unittest.TestCase):
    def test_exact_shared_peak_trough_fraction(self):
        p = multi_cash979()
        s = list(samples994(p))
        i = next(i for i,x in enumerate(s[1:],1) if x.marks)
        s[i] = replace(s[i],marks=tuple(replace(m,price=Fraction(1)) for m in s[i].marks))
        samples = tuple(s)
        rows = curve994(p,samples,0)
        high = rows[0].equity
        worst = Fraction(0)
        for row in rows:
            high = max(high,row.equity)
            worst = max(worst,(high-row.equity)/high)
        self.assertEqual(drawdown996(p,samples,0).maximum,worst)
        self.assertGreater(worst,0)

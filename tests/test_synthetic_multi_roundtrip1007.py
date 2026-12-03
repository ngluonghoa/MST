import unittest
from fractions import Fraction
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_budget969 import metrics977
from swing_trading.synthetic_multi_roundtrip999 import roundtrip1006,metrics1007


class MultiRoundtripMetrics1007Tests(unittest.TestCase):
    def test_full_cycle_drawdown_and_single_capital_return(self):
        p = multi_cash979()
        b,s = samples1004(p.buys),samples994(p)
        b = (replace(b[0],marks=tuple(replace(m,price=Fraction(1)) for m in b[0].marks)),)+b[1:]
        rows = roundtrip1006(p,b,s,0)
        m = metrics1007(p,b,s,0)
        high,worst = rows[0].equity,Fraction(0)
        for r in rows:
            high = max(high,r.equity)
            worst = max(worst,(high-r.equity)/high)
        budget = metrics977(p.buys)
        self.assertEqual(m.drawdown.maximum,worst)
        self.assertGreater(worst,0)
        self.assertEqual(m.performance.window_return,(rows[-1].equity-rows[0].equity)/rows[0].equity)
        self.assertEqual((m.peak_reserved,m.peak_risk,m.peak_active),
                         (budget.peak_reserved,budget.peak_risk,budget.peak_active))
        self.assertEqual(m.minimum_available,min(budget.minimum_available,*(r.cash for r in rows)))

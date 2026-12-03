import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_mark989 import curve994,metrics997


class MultiMarkMetrics997Tests(unittest.TestCase):
    def test_distinct_window_base_and_total_capital(self):
        p = multi_cash979()
        s = samples994(p)
        rows = curve994(p,s,0)
        m = metrics997(p,s,0)
        self.assertEqual(m.opening_equity,rows[0].equity)
        self.assertEqual(m.window_return,(rows[-1].equity-rows[0].equity)/rows[0].equity)
        self.assertEqual(m.closing_equity-p.buys.plan.config.initial_cash,m.ending_realized+m.ending_unrealized)

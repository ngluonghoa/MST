import unittest
from swing_trading.synthetic_roundtrip779 import equity_metrics787,equity_rows783
from test_synthetic_roundtrip781 import marks781


class Metrics787Tests(unittest.TestCase):
    def test_exact_return_and_transition_extrema(self):
        e = marks781()
        rows = equity_rows783(e)
        m = equity_metrics787(e)
        self.assertEqual(m.net_change,rows[-1].equity-rows[0].equity)
        self.assertEqual(m.observed_return,m.net_change/rows[0].equity)
        self.assertEqual(m.minimum_available_cash,min(r.available_cash for r in rows))
        self.assertEqual(m.maximum_receivables,max(r.receivables for r in rows))
        self.assertEqual(m.maximum_reserved_cash,max(r.reserved_cash for r in rows))
        self.assertEqual(m.maximum_total_risk,max(r.total_risk for r in rows))

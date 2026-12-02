from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import concurrent_result765,exposure767
from test_synthetic_concurrent760 import plan760


class Exposure767Tests(unittest.TestCase):
    def test_peaks_measured_across_replayed_transitions(self):
        p = plan760()
        r = concurrent_result765(p)
        e = exposure767(r)
        self.assertEqual(e.max_instruments,2)
        self.assertEqual(e.max_risk,sum(b.risk.risk_per_share*b.risk.order.shares for b in p.buys))
        self.assertEqual(e.max_cash_reserved,sum(b.risk.cash_per_share*b.risk.order.shares for b in p.buys))
        self.assertEqual(e.peak_capital_committed,p.config.initial_cash-e.min_available_cash)
        empty = exposure767(concurrent_result765(replace(p,buys=())))
        self.assertEqual((empty.max_risk,empty.max_cash_reserved,empty.max_instruments),(0,0,0))
        with self.assertRaises(ValueError):
            exposure767(None)

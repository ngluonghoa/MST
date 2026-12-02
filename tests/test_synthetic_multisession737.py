from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import multi_session735,apply_reserved_buy737
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_portfolio676 import reserved676,partial676
from test_synthetic_multisession730 import schedule730


class Reserved737Tests(unittest.TestCase):
    def test_exact_cash_and_risk_across_sessions(self):
        s = schedule730()
        base = reserved676()
        full = apply_reserved_buy737(base,multi_session735(s))
        self.assertEqual(len(full.lots),2)
        self.assertEqual(full.reservations,())
        self.assertEqual(full.cash,base.cash-sum(x.acquisition_cost for x in full.lots))
        self.assertEqual(full.total_risk,base.total_risk)
        self.assertEqual(full.as_of,s.cutoff)
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        cancel = apply_reserved_buy737(base,multi_session735(s,t))
        self.assertEqual(len(cancel.lots),1)
        self.assertEqual(cancel.reservations,())
        self.assertEqual(cancel.cash,partial676().cash)
        for bad in (None,partial676(),full):
            with self.assertRaises(ValueError):
                apply_reserved_buy737(bad,multi_session735(s))
        with self.assertRaises(ValueError):
            apply_reserved_buy737(base,None)

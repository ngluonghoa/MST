from dataclasses import replace
import unittest
from swing_trading.synthetic_multisession729 import multi_session735,report738
from swing_trading.synthetic_execution659 import Lifecycle666,Terminal666
from test_synthetic_portfolio676 import reserved676
from test_synthetic_multisession730 import schedule730


class Report738Tests(unittest.TestCase):
    def test_deterministic_cash_risk_and_terminal_metrics(self):
        s = schedule730()
        b = reserved676()
        r = multi_session735(s)
        a = report738(b,r)
        self.assertEqual(a,report738(b,r))
        self.assertEqual((a.filled_shares,a.remaining_shares,a.state),(200,0,Lifecycle666.FILLED))
        self.assertEqual(a.gross_cash_spent,b.cash-a.available_cash)
        self.assertEqual(a.reserved_cash,0)
        self.assertEqual(a.total_risk,b.total_risk)
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        cancelled = report738(b,multi_session735(s,t))
        self.assertEqual((cancelled.filled_shares,cancelled.remaining_shares),(100,100))
        self.assertNotEqual(a.digest,cancelled.digest)
        self.assertFalse(a.validated_backtest)
        self.assertEqual(a.decision,"NO_TRADE")
        with self.assertRaises(ValueError):
            report738(None,r)

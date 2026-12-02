import unittest
from swing_trading.synthetic_multisell739 import multi_sell746,sell_report747
from test_synthetic_multisell744 import two_sessions744


class Report747Tests(unittest.TestCase):
    def test_exact_realized_cash_and_risk_no_premature_credit(self):
        a = two_sessions744()
        r = multi_sell746(a)
        s = sell_report747(r)
        self.assertEqual(s,sell_report747(r))
        self.assertEqual((s.filled_shares,s.remaining_shares),(200,0))
        self.assertEqual(s.net_pnl,s.net_proceeds-s.cost_basis)
        self.assertEqual(s.pending_cash_increase,s.net_proceeds)
        self.assertEqual(s.available_cash,a.schedule.initial.available_cash)
        self.assertEqual(s.released_risk,a.schedule.initial.total_risk-r.liquidation.total_risk)
        self.assertFalse(s.validated_backtest)
        self.assertEqual(s.decision,"NO_TRADE")
        with self.assertRaises(ValueError):
            sell_report747(None)

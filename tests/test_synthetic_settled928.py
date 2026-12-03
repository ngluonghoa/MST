from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_settled919 import replay925,report928
from test_synthetic_settled919 import plan919


class Report928Tests(unittest.TestCase):
    def test_exact_realized_and_unsettled_no_authority(self):
        p = plan919()
        r = report928(replay925(p))
        self.assertEqual((r.requested,r.filled,r.remaining,r.remaining_holdings),(600,600,0,0))
        self.assertEqual(r.realized_pnl,Fraction(14607,10))
        self.assertEqual(r.unsettled_proceeds,Fraction(35862,5))
        self.assertEqual(r.usable_cash,Fraction(42883,10))
        z = report928(replay925(replace(p,releases=())))
        self.assertEqual((z.filled,z.remaining,z.remaining_holdings,z.unsettled_proceeds),(0,600,600,0))
        self.assertNotEqual(z.digest,r.digest)
        self.assertFalse(r.real_settlement_verified)
        self.assertEqual(r.decision,"NO_TRADE")

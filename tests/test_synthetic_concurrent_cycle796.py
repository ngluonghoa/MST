import unittest
from swing_trading.synthetic_concurrent_cycle789 import ConcurrentChain795,realized796
from test_synthetic_concurrent_cycle793 import cycles793


class Realized796Tests(unittest.TestCase):
    def test_cash_and_closed_lot_pool_with_idle_cycle(self):
        a,b = cycles793()
        x = realized796(ConcurrentChain795((a,b)))
        self.assertEqual(x,realized796(ConcurrentChain795((a,))))
        self.assertEqual(x.cash.final_cash-x.cash.initial_cash,x.cash.realized_net_pnl)
        self.assertEqual(x.outcomes.count,4)
        with self.assertRaises(ValueError):
            realized796(None)

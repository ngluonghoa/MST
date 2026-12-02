import unittest
from swing_trading.synthetic_cycles749 import CycleChain752,chain_cash753
from test_synthetic_cycles750 import second750


class Cash753Tests(unittest.TestCase):
    def test_exact_cash_conservation_across_cycles(self):
        a,b = second750()
        s = chain_cash753(CycleChain752((a,b)))
        self.assertEqual(s.realized_net_pnl,sum(x.net_pnl for c in (a,b) for x in c.final.sales))
        self.assertEqual(s.final_cash-s.initial_cash,s.realized_net_pnl)
        self.assertEqual(s.return_on_initial_cash,s.realized_net_pnl/s.initial_cash)
        with self.assertRaises(ValueError):
            chain_cash753(None)

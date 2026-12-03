import unittest
from functools import lru_cache
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_execution1069 import cycle1069


@lru_cache(maxsize=1)
def evidence1069():
    return cycle1069(study1050().primary.cycles[0])


class CycleExecution1069Tests(unittest.TestCase):
    def test_exact_settled_execution_denominators(self):
        e = evidence1069()
        self.assertEqual(e.holding.remaining_shares,0)
        self.assertEqual(e.holding.realized_shares,e.orders.sell.executed_shares)
        self.assertEqual(sum(l.net_pnl for l in e.lots),e.net_pnl)
        with self.assertRaisesRegex(ValueError,"MST_1069_EXACT_CYCLE"):
            cycle1069(None)

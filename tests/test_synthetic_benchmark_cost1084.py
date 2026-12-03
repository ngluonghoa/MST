import unittest
from functools import lru_cache
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_cost1079 import chain1084


@lru_cache(maxsize=1)
def chain_costs1084():
    return chain1084(study1050().primary)


class ChainCosts1084Tests(unittest.TestCase):
    def test_exact_chain_capital_and_component_conservation(self):
        c = study1050().primary
        r = chain_costs1084()
        self.assertEqual(r.initial_cash,c.initial_cash)
        self.assertEqual(r.totals.net_pnl,c.final_cash-c.initial_cash)
        self.assertEqual(r.totals.total_cost,sum(x.totals.total_cost for x in r.cycles))
        with self.assertRaisesRegex(ValueError,"EXACT_CHAIN"):
            chain1084(None)

import unittest
from functools import lru_cache
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_cost1079 import cycle1083


@lru_cache(maxsize=1)
def cycles1083():
    return tuple(cycle1083(c) for c in study1050().primary.cycles)


class MultiBookCost1083Tests(unittest.TestCase):
    def test_global_fills_and_exact_funding(self):
        chain = study1050().primary
        for c,r in zip(chain.cycles,cycles1083()):
            self.assertEqual(r.totals.net_pnl,c.settled_cash-c.plan.buys.plan.config.initial_cash)
            self.assertEqual(len(r.rows),len({(x.fill.order_id,x.fill.observation_id) for x in r.rows}))
        with self.assertRaisesRegex(ValueError,"EXACT_SETTLED_CYCLE"):
            cycle1083(None)

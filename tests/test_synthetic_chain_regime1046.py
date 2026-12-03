import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import contributions1046
from swing_trading.synthetic_multi_regime1019 import Regime1019


class ChainContributions1046Tests(unittest.TestCase):
    def test_each_cycle_includes_all_regimes_and_exact_pnl(self):
        s = chain_study1039()
        rows = contributions1046(s)
        self.assertEqual(len(rows),len(s.chain.cycles)*len(Regime1019))
        for i, cycle in enumerate(s.chain.cycles):
            self.assertEqual(sum(r.realized_pnl for r in rows if r.cycle_index==i),
                             cycle.settled_cash-cycle.plan.buys.plan.config.initial_cash)

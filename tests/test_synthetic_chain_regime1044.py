import unittest
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import outcomes1044
from swing_trading.synthetic_multi_cycles1029 import outcomes1034


class ChainOutcomes1044Tests(unittest.TestCase):
    def test_after_cost_pnl_and_closed_lot_counts_reconcile(self):
        s = chain_study1039()
        rows = outcomes1044(s)
        self.assertEqual(sum(r.realized_pnl for r in rows),s.chain.final_cash-s.chain.initial_cash)
        self.assertEqual(sum(r.distribution.count for r in rows),outcomes1034(s.chain).distribution.count)

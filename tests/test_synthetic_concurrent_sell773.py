from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import replay_sell773
from test_synthetic_concurrent_sell771 import receipts771


class Replay773Tests(unittest.TestCase):
    def test_shared_risk_and_cash_across_symbols(self):
        _,e = receipts771()
        states = replay_sell773(e)
        self.assertEqual(len(states),9)
        self.assertEqual(states[4].held_shares,0)
        self.assertEqual(states[4].available_cash,states[0].available_cash)
        self.assertEqual(states[-1].pending_proceeds,0)
        self.assertEqual(states[-1].settled_proceeds,sum(r.proceeds for r in e.receipts))
        self.assertTrue(all(x.total_risk>=0 and x.pending_proceeds>=0 for x in states))
        partial = replay_sell773(replace(e,receipts=e.receipts[:1]))[-1]
        self.assertGreater(partial.pending_proceeds,0)
        self.assertEqual(partial.available_cash,states[0].available_cash+e.receipts[0].proceeds)

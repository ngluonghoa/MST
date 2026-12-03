import unittest
from swing_trading.synthetic_shared_budget899 import events901,Kind901
from test_synthetic_shared_budget899 import budget899


class Events901Tests(unittest.TestCase):
    def test_reserve_precedes_shared_fills(self):
        events = events901(budget899())
        self.assertEqual(tuple(e.kind for e in events[:2]),(Kind901.RESERVE,Kind901.RESERVE))
        self.assertEqual(sum(e.shares for e in events if e.kind is Kind901.FILL),600)
        self.assertEqual(len({(e.order_id,e.observation_id) for e in events if e.kind is Kind901.FILL}),
                         sum(e.kind is Kind901.FILL for e in events))

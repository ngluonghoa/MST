import unittest
from swing_trading.synthetic_shared_sessions889 import traces894
from test_synthetic_shared_sessions892 import study892


class Carry894Tests(unittest.TestCase):
    def test_remaining_not_reset(self):
        a,b = traces894(study892())
        self.assertEqual(a.closing_remaining,(("order-0",0),("order-1",200)))
        self.assertEqual(a.closing_remaining,b.opening_remaining)
        self.assertEqual(b.closing_remaining,(("order-0",0),("order-1",0)))
        self.assertEqual(sum(f.shares for r in b.allocations for f in r.fills),200)

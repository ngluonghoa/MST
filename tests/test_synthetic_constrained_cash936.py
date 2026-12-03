import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_settled919 import plan919
from test_synthetic_execution659 import T
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import status936
from test_synthetic_constrained_cash930 import cash930

class Status936Tests(unittest.TestCase):
    def test_missing_pending_and_received_distinct(self):
        c = cash930()
        at = c.replay.plan.sells.orders.calendar.cutoff
        self.assertEqual({s.state for s in status936(c,at)},{"RELEASE_EVIDENCED_PENDING"})
        self.assertEqual({s.state for s in status936(replace(c,receipts=()),at)},{"UNRELEASED_OR_UNEVIDENCED"})
        self.assertEqual({s.state for s in status936(c,c.cutoff)},{"RECEIVED"})

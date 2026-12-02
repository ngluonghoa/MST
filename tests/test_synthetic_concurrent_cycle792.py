from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_cycle789 import ClosedConcurrent792
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from test_synthetic_roundtrip781 import marks781


class Closed792Tests(unittest.TestCase):
    def test_only_flat_fully_settled_cycle(self):
        e = marks781()
        c = ClosedConcurrent792(e)
        self.assertEqual(c.settled_cash,e.trip.sell.final.available_cash)
        with self.assertRaises(ValueError):
            ClosedConcurrent792(None)
        t = e.trip
        sell = concurrent_sell774(replace(t.sell.evidence,receipts=()))
        # Remove receipt points, retain the final cutoff snapshot.
        n = len(t.sell.evidence.receipts)
        obs = e.observations[:-n-1]+(replace(e.observations[-1],ordinal=len(e.observations)-n-1),)
        with self.assertRaises(ValueError):
            ClosedConcurrent792(replace(e,trip=ConcurrentRoundTrip777(t.buy,sell),observations=obs))

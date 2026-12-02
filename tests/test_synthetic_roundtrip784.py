from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_roundtrip779 import settlement_deltas784
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from swing_trading.synthetic_roundtrip779 import RoundTripMarks781
from test_synthetic_roundtrip781 import marks781


class Settlement784Tests(unittest.TestCase):
    def test_explicit_settlement_transfer(self):
        e = marks781()
        rows = settlement_deltas784(e)
        self.assertEqual(len(rows),4)
        self.assertEqual(sum((r.released_cash for r in rows),Fraction(0)),e.trip.sell.final.settled_proceeds)
        self.assertTrue(all(r.transition.kind=="CashReceipt684" for r in rows))
        t = e.trip
        pending = ConcurrentRoundTrip777(t.buy,concurrent_sell774(replace(t.sell.evidence,receipts=())))
        count = len(t.sell.evidence.receipts)
        obs = e.observations[:-count-1]+(replace(e.observations[-1],ordinal=len(e.observations)-count-1),)
        self.assertEqual(settlement_deltas784(RoundTripMarks781(pending,obs)),())

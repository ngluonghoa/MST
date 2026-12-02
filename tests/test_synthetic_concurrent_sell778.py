from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774,round_trip_report778
from test_synthetic_concurrent_sell771 import receipts771


class Report778Tests(unittest.TestCase):
    def test_integrated_round_trip_and_evidence_digest(self):
        b,e = receipts771()
        trip = ConcurrentRoundTrip777(b,concurrent_sell774(e))
        r = round_trip_report778(trip)
        self.assertEqual(r,round_trip_report778(trip))
        self.assertEqual(r.remaining_shares,0)
        self.assertEqual(r.remaining_risk,0)
        self.assertEqual(r.outcomes.closed_count,4)
        self.assertEqual(r.capital.pending_new_cash,0)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.validated_backtest)
        other = round_trip_report778(ConcurrentRoundTrip777(b,concurrent_sell774(replace(e,receipts=()))))
        self.assertNotEqual(r.digest,other.digest)
        self.assertGreater(other.capital.pending_new_cash,0)
        with self.assertRaises(ValueError):
            round_trip_report778(None)

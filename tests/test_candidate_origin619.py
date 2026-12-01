"""§619 B4 historical origin bound to the exact evaluated snapshot and request."""
from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.candidate_events591 import inspect_origin591
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591


class CandidateOrigin619Tests(unittest.TestCase):
    def test_origin_exact_evaluated_snapshot_and_scope(self):
        for strategy in Strategy:
            d,e=fixture591("B4",strategy)
            w=inspect_origin591(d,e)
            self.assertIsNotNone(w)
            self.assertEqual(w.kind,"BULLISH_TRANSITION")
            self.assertEqual(w.key.strategy,strategy)
            self.assertIsNone(inspect_origin591(replace(d,as_of_utc=d.as_of_utc+timedelta(seconds=1)),e))
            r=e.private_variant
            self.assertIsNone(inspect_origin591(d,replace(e,private_variant=replace(r,private_request=None))))
            self.assertIsNone(inspect_origin591(d,replace(e,private_variant=replace(r,private_request=replace(r.private_request,plan=object())))))
            self.assertIsNone(inspect_origin591(d,replace(e,completed_phases=())))

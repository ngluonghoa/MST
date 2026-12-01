"""§623 reject duplicate or orphan historical origin inventory in primary selection; fictional evidence only."""
import unittest
from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _select594
from test_candidate_origin591 import fixture591

class CandidateOrigin623Tests(unittest.TestCase):
    def test_duplicate_and_orphan_origin_rejected(self):
        d,e=fixture591()
        t,o=inspect_trigger593(d,e),inspect_origin591(d,e)
        self.assertIsNotNone(o)
        self.assertIsNotNone(t)
        with self.assertRaisesRegex(ValueError,"MST_623_EXACT_ORIGIN_INVENTORY"):
            _select594((e,),(t,),(o,o))
        with self.assertRaisesRegex(ValueError,"MST_623_EXACT_ORIGIN_INVENTORY"):
            _select594((),(),(o,))

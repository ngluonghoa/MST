"""§622 require historical origin for primary designation in event-dependent zones; fictional evidence only."""
from dataclasses import replace
import unittest
from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _select594
from test_candidate_origin591 import fixture591

class CandidatePrimary622Tests(unittest.TestCase):
    def test_required_origin_not_inferred_from_single_trigger(self):
        for zone in ("B4","B5"):
            d,e=fixture591(zone)
            t,o=inspect_trigger593(d,e),inspect_origin591(d,e)
            self.assertIsNotNone(t)
            self.assertIsNotNone(o)
            self.assertEqual(_select594((e,),(t,),(o,))[0].primary,t.key)
            self.assertIsNone(_select594((e,),(t,),())[0].primary)
            self.assertIsNone(_select594((e,),(t,),(replace(o,kind="OTHER"),))[0].primary)

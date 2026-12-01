"""§594 conditional specificity, no first match or blanket rank."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _select594, select_candidates594
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591


class CandidateSelection594Tests(unittest.TestCase):
    def test_specific_breakout_over_generic_on_exact_same_trigger(self):
        d,e=fixture591("B5")
        t=inspect_trigger593(d,e)
        o=inspect_origin591(d,e)
        self.assertIsNotNone(t)
        self.assertIsNotNone(o)
        k=VariantKey589("B2",Strategy.SHORT,"B2/BASE")
        q=replace(e,private_variant=replace(e.private_variant,key=k))
        # Synthetic relationship-only test, not an independent detector pass.
        rows=_select594((q,e),(replace(t,key=k),t),(o,))
        self.assertEqual(rows[0].primary,t.key)
        self.assertEqual(rows[0].secondary,(k,))
        self.assertIsNone(_select594((q,e),(replace(t,key=k),t),())[0].primary)
        self.assertEqual(len(_select594((q,e),(replace(t,key=k,event_id="other"),t),(o,))),2)

    def test_no_priority_when_origin_or_trigger_unbound(self):
        d,e=fixture591()
        self.assertIsNotNone(select_candidates594(d,(e,))[0].primary)
        self.assertIsNone(_select594((e,),(),())[0].primary)

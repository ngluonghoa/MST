"""§624 require causal prior event for bullish specificity and primary; fictional evidence only."""
from dataclasses import replace
import unittest
from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _select594
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591

class CandidateCausal624Tests(unittest.TestCase):
    def test_trigger_cannot_be_its_own_prior_breakout(self):
        d,e=fixture591("B5")
        t,o=inspect_trigger593(d,e),inspect_origin591(d,e)
        self.assertIsNotNone(t)
        self.assertIsNotNone(o)
        k=VariantKey589("B2",Strategy.SHORT,"B2/BASE")
        q=replace(e,private_variant=replace(e.private_variant,key=k))
        self.assertEqual(_select594((q,e),(replace(t,key=k),t),(o,))[0].primary,t.key)
        bad=replace(o,event_id=t.event_id,private_bar=t.private_bar)
        self.assertIsNone(_select594((q,e),(replace(t,key=k),t),(bad,))[0].primary)
        self.assertIsNone(_select594((e,),(t,),(bad,))[0].primary)

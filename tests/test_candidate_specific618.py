"""§618 conditional S7 specificity relative to generic S2, fictional relation only."""
from dataclasses import replace
import unittest
from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _select594
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s7_holdings490 import S7StrictPlan491
from test_candidate_rf599 import evidence599
from test_s7_holdings490 import fixture


class CandidateSpecific618Tests(unittest.TestCase):
    def test_breakdown_specific_only_on_exact_shared_trigger(self):
        for strategy in Strategy:
            d,p=fixture(Timeframe.H1,strategy)
            e=evidence599(d,"S7",strategy,"S7/F_MICRO_BREAK",S7StrictPlan491(p))
            t=inspect_trigger593(d,e)
            o=inspect_origin591(d,e)
            self.assertIsNotNone(t)
            self.assertIsNotNone(o)
            k=VariantKey589("S2",strategy,"S2/BASE")
            q=replace(e,private_variant=replace(e.private_variant,key=k))
            other=replace(t,key=k)
            # Synthetic relation only, not evidence of an independent S2 pass.
            self.assertEqual(_select594((q,e),(other,t),(o,))[0].primary,t.key)
            self.assertEqual(_select594((q,e),(other,t),(o,))[0].secondary,(k,))
            self.assertIsNone(_select594((q,e),(other,t),())[0].primary)
            self.assertIsNone(_select594((q,e),(other,t),(replace(o,kind="BULLISH_BREAKOUT"),))[0].primary)
            self.assertIsNone(_select594((q,e),(other,t),(replace(o,event_id=t.event_id,private_bar=t.private_bar),))[0].primary)
            self.assertEqual(len(_select594((q,e),(replace(other,event_id="other"),t),(o,))),2)

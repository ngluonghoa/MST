"""§592 same-origin candidate ideas without side or strategy conflation."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_origin591, group_origins592, _group592
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591


class CandidateGrouping592Tests(unittest.TestCase):
    def test_exact_origin_dedup_and_strategy_separation(self):
        d,e=fixture591()
        w=inspect_origin591(d,e)
        k=VariantKey589("B5",Strategy.SHORT,"B5/E_RECLAIM")
        q=replace(e,private_variant=replace(e.private_variant,key=k))
        # Isolated relationship fixture; no detector evidence is created by this helper.
        ideas=_group592((e,q),(w,replace(w,key=k)))
        self.assertEqual(len(ideas),1)
        self.assertEqual(ideas[0].members,(w.key,k))
        for k2 in (VariantKey589("B5",Strategy.SWING,"B5/E_RECLAIM"),
                   VariantKey589("S6",Strategy.SHORT,"S6/BASE")):
            q2=replace(q,private_variant=replace(q.private_variant,key=k2))
            self.assertEqual(len(_group592((e,q2),(w,replace(w,key=k2)))),2)
        self.assertEqual(len(_group592((e,q),(w,replace(w,key=k,event_id="distinct")))),2)

    def test_unbound_is_not_silently_deduplicated(self):
        d,e=fixture591()
        self.assertEqual(len(group_origins592(d,(e,))),1)
        self.assertEqual(group_origins592(d,(replace(e,completed_phases=()),)),())
        self.assertIsNone(_group592((e,),())[0].private_origin)
        with self.assertRaises(ValueError):
            _group592((e,e),())

"""§625 distinguish revision-conflicting same-frame trigger evidence; fictional evidence only."""
from dataclasses import replace
import unittest
from swing_trading.candidate_events591 import inspect_trigger593, _conflicts595
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591

class CandidateRevision625Tests(unittest.TestCase):
    def test_same_bar_revision_conflict_not_same_evidence(self):
        d,e=fixture591()
        t=inspect_trigger593(d,e)
        self.assertIsNotNone(t)
        k=VariantKey589("S6",Strategy.SHORT,"S6/BASE")
        s=replace(e,private_variant=replace(e.private_variant,key=k))
        bar=t.private_bar
        newer=replace(bar,observation_revision=replace(bar.observation_revision,
            source_revision_or_payload_digest="different-revision"))
        self.assertEqual(_conflicts595((e,s),(t,replace(t,key=k)))[0].reason,"SAME_FRAME_CONFLICT_NO_TRADE")
        r=_conflicts595((e,s),(t,replace(t,key=k,private_bar=newer)))[0]
        self.assertEqual(r.reason,"SAME_FRAME_REVISION_CONFLICT_NO_TRADE")
        self.assertEqual(r.decision,"NO_TRADE")

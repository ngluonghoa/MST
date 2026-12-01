"""§590 strict complete prefix only; no legacy geometry promotion."""
from dataclasses import replace
import unittest

from swing_trading.b8_causal_execution579 import B8StrictPlan588
from swing_trading.candidate_inventory589 import evaluate_variants589, inventory_evidence590, evidence590
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.range_baseline_preview385 import RangeEnginePreview385
from test_b8_portfolio587 import fixture587
from test_b8_base415 import fixture


class CandidateEvidence590Tests(unittest.TestCase):
    def test_real_strict_and_unconfigured(self):
        d,p,v=fixture587()
        r=evaluate_variants589(d,requests=(BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p)),))
        e=inventory_evidence590(r)
        q=next(x for x in e if x.private_variant.key.zone_id=="B8" and x.complete)
        self.assertEqual(q.completed_phases,("R0","R_C","R_E","R_F"))
        self.assertEqual(sum(x.complete for x in e),1)

    def test_legacy_and_corrupt_prefix(self):
        d,p=fixture()
        r=evaluate_variants589(d,requests=(BaselinePreviewRequest375("B8",Strategy.SHORT,"B8/BASE",p),))
        self.assertFalse(any(x.complete for x in inventory_evidence590(r)))
        d,p,v=fixture587()
        r=evaluate_variants589(d,requests=(BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p)),))
        row=next(x for x in r.rows if x.private_row is not None)
        a=row.private_row.private_preview.assessments
        def changed(seq):
            return replace(row,private_row=replace(row.private_row,private_preview=RangeEnginePreview385(seq)))
        q=evidence590(changed(a[:1]+((a[1][0],replace(a[1][1],candidate_evidence_complete=False)),)+a[2:]))
        self.assertEqual(q.completed_phases,("R0",))
        with self.assertRaises(ValueError):
            evidence590(changed(a[::-1]))
        with self.assertRaises(ValueError):
            inventory_evidence590(replace(r,rows=r.rows[:-1]))

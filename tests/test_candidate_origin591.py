"""§591 source-bound bullish origin evidence, fictional."""
from dataclasses import replace
import unittest

from swing_trading.b4_strict548 import B4StrictPlan548
from swing_trading.b5_strict561 import B5StrictPlan561
from swing_trading.candidate_events591 import inspect_origin591
from swing_trading.candidate_inventory589 import evaluate_variants589, inventory_evidence590
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from test_b4_portfolio547 import fixture547
from test_b5_portfolio560 import fixture560


def fixture591(zone="B4",strategy=Strategy.SHORT):
    if zone=="B4":
        d,p=fixture547(strategy)
        req=BaselinePreviewRequest375(zone,strategy,"B4/BASE",B4StrictPlan548(p))
    else:
        d,p=fixture560(strategy)
        req=BaselinePreviewRequest375(zone,strategy,"B5/E_RECLAIM",B5StrictPlan561(p))
    inv=evaluate_variants589(d,requests=(req,))
    e=next(x for x in inventory_evidence590(inv) if x.private_variant.key.variant_id==req.variant_id
           and x.private_variant.key.strategy is strategy)
    return d,e


class CandidateOrigin591Tests(unittest.TestCase):
    def test_both_origin_types_and_strategy(self):
        for z in ("B4","B5"):
            for s in Strategy:
                d,e=fixture591(z,s)
                w=inspect_origin591(d,e)
                self.assertIsNotNone(w)
                self.assertEqual(w.key.strategy,s)
                self.assertIn(w.event_id,w.private_bar.source_event_ids)
                self.assertLessEqual(w.private_bar.verified_at_utc,d.as_of_utc)

    def test_no_origin_without_completed_context_or_source(self):
        d,e=fixture591()
        self.assertIsNone(inspect_origin591(d,replace(e,completed_phases=())))
        empty=replace(d,buckets=tuple((f,()) for f,_ in d.buckets))
        self.assertIsNone(inspect_origin591(empty,e))

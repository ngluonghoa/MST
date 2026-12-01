"""§598 same-engine cross-zone candidate projection and aggregate risk."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b8_causal_execution579 import B8StrictPlan588
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.position_risk596 import AggregateBudget598, aggregate_risk598, evaluate_cross_zone598
from swing_trading.unified_mode459 import EngineMode
from test_b8_portfolio587 import fixture587
from test_unified_mode459 import profile


class CrossZoneRisk598Tests(unittest.TestCase):
    def test_same_candidate_modes_and_actual_hypothetical_budget(self):
        d,p,v=fixture587()
        req=BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p))
        r=evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,profile=profile((req,)))
        q=evaluate_cross_zone598(d,mode=EngineMode.VALIDATION,profile=profile((req,)))
        self.assertEqual(r.private_inventory,q.private_inventory)
        self.assertEqual(r.private_evidence,q.private_evidence)
        self.assertFalse(r.action_eligible)
        self.assertEqual(r.decision,"NO_TRADE")
        k=next(e.private_variant.key for e in r.private_evidence if e.complete)
        b=AggregateBudget598(Strategy.SHORT,p.portfolio.currency_policy,p.portfolio.price_unit_multiplier,
            D(10000),D(160),D(0),D(".2"),d.as_of_utc,0)
        a=aggregate_risk598(d,r.private_evidence,budget=b,representatives=(k,))
        self.assertEqual(a.state,"MATCH_CANDIDATE",a.reason)
        self.assertEqual(a.private_cash,D(160))
        self.assertFalse(a.action_eligible)
        self.assertEqual(aggregate_risk598(d,r.private_evidence,budget=replace(b,available_cash=D(159)),representatives=(k,)).state,"NONMATCH")
        self.assertEqual(aggregate_risk598(d,r.private_evidence,budget=b,representatives=(k,k)).state,"BLOCKED")
        self.assertEqual(aggregate_risk598(d,r.private_evidence,budget=replace(b,currency_policy="other"),representatives=(k,)).state,"MISSING_INPUT")

    def test_no_implicit_production_or_no_signal(self):
        d,p,v=fixture587()
        with self.assertRaises(ValueError):
            evaluate_cross_zone598(d,mode=EngineMode.PRODUCTION,profile=profile(()))
        r=evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,profile=profile(()))
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(any(e.complete for e in r.private_evidence))
        self.assertEqual(r.private_ideas,())

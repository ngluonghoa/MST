"""§626 block aggregate risk calculated from a different evaluated snapshot; fictional evidence only."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest
from swing_trading.b8_causal_execution579 import B8StrictPlan588
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.position_risk596 import AggregateBudget598, aggregate_risk598
from swing_trading.unified_mode459 import EngineMode
from swing_trading.position_risk596 import evaluate_cross_zone598
from test_b8_portfolio587 import fixture587
from test_unified_mode459 import profile

def fixture626():
    d,p,v=fixture587()
    req=BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p))
    result=evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,profile=profile((req,)))
    e=next(x for x in result.private_evidence if x.complete)
    b=AggregateBudget598(Strategy.SHORT,p.portfolio.currency_policy,p.portfolio.price_unit_multiplier,
                         D(10000),D(160),D(0),D(".2"),d.as_of_utc,0)
    return d,p,req,e,b

class AggregateSnapshot626Tests(unittest.TestCase):
    def test_stale_evaluated_evidence_cannot_reuse_fresh_budget(self):
        d,p,req,e,b=fixture626()
        k=e.private_variant.key
        self.assertEqual(aggregate_risk598(d,(e,),budget=b,representatives=(k,)).state,"MATCH_CANDIDATE")
        fresh=replace(d,as_of_utc=d.as_of_utc+timedelta(seconds=1))
        r=aggregate_risk598(fresh,(e,),budget=replace(b,known_at_utc=fresh.as_of_utc),representatives=(k,))
        self.assertEqual(r.reason,"AGGREGATE_EVIDENCE_SNAPSHOT_MISMATCH")
        self.assertIsNone(r.private_cash)

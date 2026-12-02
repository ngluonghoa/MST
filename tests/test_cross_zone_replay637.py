"""§637 replay aggregate risk only with explicitly matched cutoff budgets and representatives; fixture-only."""
from dataclasses import replace
from decimal import Decimal as D
import unittest
from swing_trading.cross_zone_validation630 import RiskRequest637, risk_replay637
from swing_trading.position_risk596 import AggregateBudget598
from swing_trading.contracts import Strategy
from test_cross_zone_replay630 import fixture630, run630

class RiskReplay637Tests(unittest.TestCase):
    def test_budget_is_explicit_per_cutoff_never_carried_forward(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        a,b=r.private_frames
        k=next(e.private_variant.key for e in a.private_preview.private_evidence if e.complete)
        budget=AggregateBudget598(Strategy.SHORT,"fixture-currency",D(1),D(10000),D(160),D(0),D(".2"),a.cutoff_utc,0)
        req=RiskRequest637(a.cutoff_utc,budget,(k,))
        result=risk_replay637(r,requests=(req,))
        self.assertEqual(result[0].private_risk.state,"MATCH_CANDIDATE")
        self.assertEqual(result[1].reason,"RISK_REQUEST_NOT_PROVIDED")
        self.assertFalse(result[0].private_risk.action_eligible)
        stale=risk_replay637(r,requests=(replace(req,cutoff_utc=b.cutoff_utc),))
        self.assertEqual(stale[1].reason,"BUDGET_CLOCK_OR_FRESHNESS")
        for bad in ((req,req),[req],(replace(req,cutoff_utc=p.frozen_at_utc),)):
            with self.assertRaises(ValueError):
                risk_replay637(r,requests=bad)

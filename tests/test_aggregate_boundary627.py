"""§627 bind aggregate portfolio terms to the original evaluated variant request; fictional evidence only."""
from dataclasses import replace
import unittest
from swing_trading.position_risk596 import aggregate_risk598, _portfolio_terms598
from swing_trading.b8_causal_execution579 import B8StrictPlan588
from test_aggregate_boundary626 import fixture626

class AggregatePlan627Tests(unittest.TestCase):
    def test_replaced_portfolio_terms_cannot_reuse_prior_proof(self):
        d,p,req,e,b=fixture626()
        row=e.private_variant
        changed=replace(req,plan=B8StrictPlan588(replace(p,portfolio=replace(p.portfolio,available_cash=p.portfolio.available_cash+1))))
        fake=replace(e,private_variant=replace(row,private_request=changed))
        self.assertIsNotNone(_portfolio_terms598(e))
        self.assertIsNone(_portfolio_terms598(fake))
        self.assertEqual(aggregate_risk598(d,(fake,),budget=b,representatives=(row.key,)).state,"MISSING_INPUT")

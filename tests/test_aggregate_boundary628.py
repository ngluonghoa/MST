"""§628 reconcile aggregate exposure against original portfolio risk arithmetic and caps; fictional evidence only."""
from dataclasses import replace
from decimal import Decimal as D
import unittest
from unittest.mock import patch
from swing_trading.position_risk596 import _exposure598, _portfolio_proof598
from test_aggregate_boundary626 import fixture626

class AggregateArithmetic628Tests(unittest.TestCase):
    def test_original_portfolio_arithmetic_reconciled(self):
        d,p,req,e,b=fixture626()
        proof=_portfolio_proof598(e)
        self.assertIsNotNone(proof)
        self.assertIsNotNone(_exposure598(e,b))
        for changed in (replace(proof,total_risk=proof.total_risk+D(1)),
                        replace(proof,cash_required=p.portfolio.available_cash+D(1)),
                        replace(proof,state="BLOCKED")):
            with patch("swing_trading.position_risk596._portfolio_proof598",return_value=changed):
                self.assertIsNone(_exposure598(e,b))


class OriginNegativeCoverage628Tests(unittest.TestCase):
    def test_origin_phase_scope_and_exact_bar_guard(self):
        from datetime import timedelta
        from swing_trading.candidate_events591 import (
            inspect_origin591, _prior_bar609, _assessments590)
        from swing_trading.contracts import Strategy
        from swing_trading.s6_holdings484 import S6StrictPlan485
        from test_candidate_origin591 import fixture591
        from test_candidate_rf599 import evidence599
        from test_s6_holdings484 import fixture
        d,p=fixture()
        cases=[fixture591("B4"),fixture591("B5"),
               (d,evidence599(d,"S6",Strategy.SHORT,"S6/BASE",S6StrictPlan485(p)))]
        for d,e in cases:
            with self.subTest(zone=e.private_variant.key.zone_id):
                w=inspect_origin591(d,e)
                self.assertIsNotNone(w)
                route,proof=_assessments590(e.private_variant)[0]
                for assessments in ((),((replace(route,phase="R_C"),proof),),
                                    ((replace(route,strategy=Strategy.SWING),proof),),
                                    ((route,object()),)):
                    with patch("swing_trading.candidate_events591._assessments590",
                               return_value=assessments):
                        self.assertIsNone(inspect_origin591(d,e))
                with patch("swing_trading.candidate_events591._origin_fields591",
                           return_value=None):
                    self.assertIsNone(inspect_origin591(d,e))
                with patch("swing_trading.candidate_events591._prior_bar609",
                           return_value=None):
                    self.assertIsNone(inspect_origin591(d,e))
                b=w.private_bar
                tf=b.market_bar_key.timeframe
                idx=next(i for i,r in enumerate(d.snapshots_for(tf)) if r.selected==b)
                args=(d,tf,idx,w.event_id,b.market_bar_key.bar_start_utc,
                      b.verified_at_utc,b.observation_revision.source_revision_or_payload_digest)
                self.assertEqual(_prior_bar609(*args),b)
                for i,v in ((2,True),(2,-1),(3,"wrong-event"),
                            (4,b.market_bar_key.bar_start_utc+timedelta(seconds=1)),
                            (5,b.verified_at_utc-timedelta(seconds=1)),(6,"wrong-revision")):
                    bad=list(args)
                    bad[i]=v
                    self.assertIsNone(_prior_bar609(*bad))

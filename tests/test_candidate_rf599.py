"""§599 exact B1 D1 price witness, later W1 corroboration retained separately."""
from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.b1_strict515 import B1StrictPlan515
from swing_trading.candidate_inventory589 import evaluate_variants589, evidence590, VariantKey589
from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_b1_portfolio514 import model
from test_b1_major508 import MAJOR


def evidence599(data,zone,strategy,variant,plan):
    req=BaselinePreviewRequest375(zone,strategy,variant,plan)
    inventory=evaluate_variants589(data,requests=(req,))
    row=next(r for r in inventory.rows if r.key==VariantKey589(zone,strategy,variant))
    return evidence590(row)


def check599(case,data,zone,strategy,variant,plan,frame,index):
    e=evidence599(data,zone,strategy,variant,plan)
    case.assertTrue(e.complete,e.reason)
    t=inspect_trigger593(data,e)
    case.assertIsNotNone(t)
    case.assertEqual(e.rf_frame,frame)
    case.assertEqual(t.private_bar,data.snapshots_for(frame)[index].selected)
    case.assertIn(t.event_id,t.private_bar.source_event_ids)
    case.assertIsNone(inspect_trigger593(data,replace(e,completed_phases=())))
    case.assertIsNone(inspect_trigger593(data,replace(e,rf_frame=None)))
    case.assertIsNone(inspect_trigger593(replace(data,as_of_utc=data.as_of_utc+timedelta(seconds=1)),e))
    return t,e


class CandidateRF599Tests(unittest.TestCase):
    def test_b1_exact_price_and_major_corroboration(self):
        for strategy in Strategy:
            for early in ("B1/E_RECLAIM","B1/E_BOS_UP"):
                for major in (False,True):
                    d,p=model(early,major,strategy)
                    m=p.prior.prior.prior.prior.prior.prior
                    g=m.prior.prior.prior.geometry if major else m.prior.prior.geometry
                    t,_=check599(self,d,"B1",strategy,MAJOR if major else early,B1StrictPlan515(p),
                                 Timeframe.D1,g.target_index)
                    if major:
                        self.assertEqual(t.private_confirmation_bar,d.snapshots_for(Timeframe.W1)[m.weekly_target_index].selected)
                        self.assertGreaterEqual(t.private_confirmation_bar.market_bar_key.bar_start_utc,t.private_bar.verified_at_utc)
                    else:
                        self.assertIsNone(t.private_confirmation_bar)

    def test_incomplete_risk_never_binds(self):
        from decimal import Decimal as D
        d,p=model(available_cash=D(0))
        e=evidence599(d,"B1",Strategy.SHORT,"B1/E_RECLAIM",B1StrictPlan515(p))
        self.assertFalse(e.complete)
        self.assertIsNone(inspect_trigger593(d,e))

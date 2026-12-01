"""§608 S8 exact higher-frame reversal after independent exhaustion evidence."""
import unittest

from swing_trading.s8_holdings497 import S8StrictPlan498
from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s8_holdings497 import fixture
from test_candidate_rf599 import check599,evidence599


class CandidateRF608Tests(unittest.TestCase):
    def test_s8_both_frames_and_strategies(self):
        for strategy in Strategy:
            for tf in (Timeframe.H1,Timeframe.D1):
                d,p=fixture(tf,strategy)
                g=p.geometry.geometry
                t,_=check599(self,d,"S8",strategy,"S8/BASE",S8StrictPlan498(p),
                             g.timeframe,g.target_index)
                self.assertNotEqual(t.event_id,g.early.exhaustion.event_id)
                d,p=fixture(tf,strategy,volume=249)
                e=evidence599(d,"S8",strategy,"S8/BASE",S8StrictPlan498(p))
                self.assertFalse(e.complete)
                self.assertIsNone(inspect_trigger593(d,e))


    def test_target_binding_and_missing_or_ambiguous_evidence(self):
        from dataclasses import replace
        from swing_trading.candidate_rf599 import target599,resolve599,frame599
        from swing_trading.b1_strict515 import B1StrictPlan515
        from test_s2_rally449 import alter
        d,p=fixture()
        g=p.geometry.geometry
        plan=S8StrictPlan498(p)
        t,e=check599(self,d,"S8",Strategy.SHORT,"S8/BASE",plan,g.timeframe,g.target_index)
        ref=target599("S8",plan)
        self.assertEqual(resolve599(d,ref),(t.event_id,t.private_bar,None))
        self.assertIsNone(target599("UNKNOWN",plan))
        self.assertIsNone(target599("B1",plan))
        self.assertIsNone(target599("B1",B1StrictPlan515(None)))
        route=e.private_variant.private_row.private_preview.assessments[-1][0]
        self.assertIsNone(frame599(route,replace(ref,frame=Timeframe.M15)))
        for q in (replace(ref,index=-1),replace(ref,index=True),replace(ref,index=999),
                  replace(ref,bar_start=d.as_of_utc),replace(ref,event_id="wrong"),
                  replace(ref,weekly_index=999)):
            self.assertIsNone(resolve599(d,q))
        b=t.private_bar
        explicit=replace(ref,event_id=t.event_id,revision=b.observation_revision.source_revision_or_payload_digest,
                         known_at=b.verified_at_utc,bar_start=b.market_bar_key.bar_start_utc)
        self.assertEqual(resolve599(d,explicit),(t.event_id,b,None))
        self.assertIsNone(resolve599(d,replace(explicit,revision="wrong")))
        self.assertIsNone(resolve599(d,replace(explicit,known_at=None)))
        rows=d.snapshots_for(g.timeframe)
        i=g.target_index
        changed=replace(rows[i],selected=replace(b,source_event_ids=("fixture-one","fixture-two")))
        other=alter(d,g.timeframe,rows[:i]+(changed,)+rows[i+1:])
        self.assertIsNone(resolve599(other,ref))
        self.assertIsNone(inspect_trigger593(other,e))
        changed_row=replace(e.private_variant,private_target599=replace(ref,index=i+1))
        self.assertIsNone(inspect_trigger593(d,replace(e,private_variant=changed_row)))

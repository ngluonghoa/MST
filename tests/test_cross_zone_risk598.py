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


    def test_budget_validation_and_independent_risk_cap(self):
        from datetime import timedelta
        d,p,v=fixture587()
        req=BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p))
        r=evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,profile=profile((req,)))
        e=r.private_evidence
        k=next(x.private_variant.key for x in e if x.complete)
        b=AggregateBudget598(Strategy.SHORT,p.portfolio.currency_policy,D(1),
            D(10000),D(160),D(0),D(".2"),d.as_of_utc,0)
        for kw in (dict(strategy="SHORT"),dict(currency_policy=""),dict(known_at_utc=None),
                   dict(max_age_seconds=True),dict(max_age_seconds=-1),dict(max_age_seconds=86401),
                   dict(equity=D("NaN")),dict(available_cash=D(-1)),dict(equity=D(0)),
                   dict(price_unit_multiplier=D(0)),dict(candidate_total_risk_fraction=D(0)),
                   dict(candidate_total_risk_fraction=D(2))):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                aggregate_risk598(d,e,budget=replace(b,**kw),representatives=(k,))
        for t in (d.as_of_utc+timedelta(seconds=1),d.as_of_utc-timedelta(seconds=1)):
            self.assertEqual(aggregate_risk598(d,e,budget=replace(b,known_at_utc=t),
                                              representatives=(k,)).reason,"BUDGET_CLOCK_OR_FRESHNESS")
        self.assertEqual(aggregate_risk598(d,e,budget=b,representatives=()).state,"BLOCKED")
        self.assertEqual(aggregate_risk598(d,(),budget=b,representatives=()).state,"MISSING_INPUT")
        self.assertEqual(aggregate_risk598(d,e,budget=replace(b,reserved_risk=D(2000)),
                                         representatives=(k,)).state,"NONMATCH")
        self.assertEqual(aggregate_risk598(d,e,budget=replace(b,price_unit_multiplier=D(2)),
                                         representatives=(k,)).state,"MISSING_INPUT")
        for reps in ([k],(None,)):
            with self.assertRaises(ValueError):
                aggregate_risk598(d,e,budget=b,representatives=reps)

    def test_position_scope_validation_and_latest_bar_rejection(self):
        from datetime import timedelta
        from swing_trading.market_data import Timeframe, PriceBasis
        from swing_trading.position_risk596 import resolve_position596, PositionState596, inspect_protective_exit597
        from test_protective_exit597 import fixture597, run597
        from test_causal_indicators import snap
        from test_s2_rally449 import alter
        d,p=fixture597()
        for kw in (dict(instrument_id=""),dict(source_id=""),dict(known_at_utc=None),
                   dict(strategy="SHORT"),dict(settled_shares=True),dict(shares=-1),
                   dict(stop_known_at_utc=None),dict(protective_stop=D("NaN")),
                   dict(stop_known_at_utc=p.stop_known_at_utc.replace(tzinfo=None))):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                resolve_position596(d,strategy=Strategy.SHORT,snapshots=(replace(p,**kw),),max_age_seconds=86400)
        for snapshots,age in (([p],60),((p,)*17,60),((p,),True),((p,),-1),((p,),86401),((None,),60)):
            with self.assertRaises(ValueError):
                resolve_position596(d,strategy=Strategy.SHORT,snapshots=snapshots,max_age_seconds=age)
        with self.assertRaises(ValueError):
            resolve_position596(d,strategy="SHORT",snapshots=(p,),max_age_seconds=60)
        self.assertIs(resolve_position596(d,strategy=Strategy.SHORT,
            snapshots=(replace(p,stop_known_at_utc=d.as_of_utc+timedelta(seconds=1)),),
            max_age_seconds=86400).state,PositionState596.UNVERIFIED)
        with self.assertRaises(ValueError):
            inspect_protective_exit597(d,strategy=Strategy.SHORT,snapshots=(p,),
                max_age_seconds=86400,timeframe=Timeframe.W1)
        self.assertEqual(run597(alter(d,Timeframe.M15,()),p).reason,"LATEST_RAW_BAR_MISSING")
        rows=d.snapshots_for(Timeframe.M15)
        late=replace(rows[-1].selected,verified_at_utc=d.as_of_utc+timedelta(seconds=1))
        from swing_trading.private_multitf_readiness import PrivateMultiTfDenied
        from swing_trading.source_quality import ResolvedBarSnapshotV12
        with self.assertRaisesRegex(PrivateMultiTfDenied,"MST_368_SELECTED_REVISION_LOOKAHEAD"):
            alter(d,Timeframe.M15,rows[:-1]+(snap(late),))
        unavailable=ResolvedBarSnapshotV12(late.market_bar_key,None,0,"NO_VISIBLE_REVISION")
        self.assertEqual(run597(alter(d,Timeframe.M15,rows[:-1]+(unavailable,)),p).reason,
                         "LATEST_RAW_BAR_NOT_CAUSAL")

    def test_actual_independent_trigger_witnesses(self):
        from swing_trading.b2_strict526 import B2StrictPlan526
        from swing_trading.s4_holdings471 import S4StrictPlan472
        from swing_trading.s6_holdings484 import S6StrictPlan485
        from swing_trading.candidate_events591 import inspect_trigger593, inspect_origin591
        from test_b2_portfolio525 import model525
        from test_s4_holdings471 import fixture as s4_fixture
        from test_s4_rejection467 import VARIANTS
        from test_s6_holdings484 import fixture as s6_fixture
        from swing_trading.market_data import Timeframe
        for strategy in Strategy:
            d,p=model525(Timeframe.H1,strategy)
            cases=[(d,BaselinePreviewRequest375("B2",strategy,"B2/BASE",B2StrictPlan526(p)))]
            d,p=s4_fixture(strategy=strategy)
            cases.append((d,BaselinePreviewRequest375("S4",strategy,VARIANTS[0],S4StrictPlan472(p))))
            d,p=s6_fixture(strategy=strategy)
            cases.append((d,BaselinePreviewRequest375("S6",strategy,"S6/BASE",S6StrictPlan485(p))))
            d,p,v=fixture587(strategy=strategy)
            cases.append((d,BaselinePreviewRequest375("B8",strategy,v,B8StrictPlan588(p))))
            for data,req in cases:
                with self.subTest(zone=req.zone_id,strategy=strategy):
                    r=evaluate_cross_zone598(data,mode=EngineMode.RESEARCH,profile=profile((req,)))
                    e=next(x for x in r.private_evidence if x.private_variant.key.zone_id==req.zone_id
                        and x.private_variant.key.strategy is strategy and x.private_variant.key.variant_id==req.variant_id)
                    self.assertTrue(e.complete)
                    t=inspect_trigger593(data,e)
                    if t is not None:
                        self.assertIn(t.event_id,t.private_bar.source_event_ids)
                        self.assertEqual(t.private_bar.market_bar_key.timeframe,e.rf_frame)
                        self.assertLessEqual(t.private_bar.verified_at_utc,data.as_of_utc)
                    if req.zone_id=="S6":
                        o=inspect_origin591(data,e)
                        self.assertIsNotNone(o)
                        self.assertEqual(o.kind,"BULLISH_BREAKOUT")
                    self.assertFalse(r.action_eligible)

    def test_origin_and_trigger_fail_closed_on_snapshot_changes(self):
        from datetime import timedelta
        from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593, _resolve591, _trigger_plan593
        from test_candidate_origin591 import fixture591
        from test_causal_indicators import snap
        from test_s2_rally449 import alter
        d,e=fixture591()
        o=inspect_origin591(d,e)
        t=inspect_trigger593(d,e)
        self.assertIsNotNone(o)
        self.assertIsNotNone(t)
        b=o.private_bar
        args=(d,o.event_id,b.market_bar_key.bar_start_utc,b.verified_at_utc)
        self.assertEqual(_resolve591(*args,None,None),b)
        self.assertIsNone(_resolve591(*args,"wrong",b.market_bar_key.timeframe))
        self.assertIsNone(_resolve591(d,"wrong",b.market_bar_key.bar_start_utc,b.verified_at_utc,None,None))
        self.assertIsNone(_resolve591(d,o.event_id,b.market_bar_key.bar_start_utc,
                                      b.verified_at_utc+timedelta(seconds=1),None,None))
        self.assertIsNone(_trigger_plan593(object()))
        row=e.private_variant
        req=row.private_request
        self.assertIsNone(inspect_trigger593(d,replace(e,private_variant=replace(row,
            private_request=replace(req,strategy=Strategy.SWING)))))
        self.assertIsNone(inspect_trigger593(d,replace(e,private_variant=replace(row,
            private_request=replace(req,plan=object())))))
        frame=t.private_bar.market_bar_key.timeframe
        rows=d.snapshots_for(frame)
        i=next(i for i,x in enumerate(rows) if x.selected==t.private_bar)
        from swing_trading.private_multitf_readiness import PrivateMultiTfDenied
        from swing_trading.source_quality import ResolvedBarSnapshotV12
        changed=replace(t.private_bar,source_event_ids=("other",))
        q=alter(d,frame,rows[:i]+(snap(changed),)+rows[i+1:])
        self.assertIsNone(inspect_trigger593(q,e))
        late=replace(t.private_bar,verified_at_utc=d.as_of_utc+timedelta(seconds=1))
        with self.assertRaisesRegex(PrivateMultiTfDenied,"MST_368_SELECTED_REVISION_LOOKAHEAD"):
            alter(d,frame,rows[:i]+(snap(late),)+rows[i+1:])
        unavailable=ResolvedBarSnapshotV12(late.market_bar_key,None,0,"NO_VISIBLE_REVISION")
        self.assertIsNone(inspect_trigger593(alter(d,frame,rows[:i]+(unavailable,)+rows[i+1:]),e))

    def test_relationship_inventory_and_overlap_boundaries(self):
        from swing_trading.candidate_events591 import (inspect_origin591, inspect_trigger593,
            _specific594, _select594, _conflicts595, TradeIdea592, CandidateSelection594)
        from swing_trading.candidate_inventory589 import VariantKey589
        from swing_trading.position_risk596 import _components598
        from test_candidate_origin591 import fixture591
        d,e=fixture591()
        t=inspect_trigger593(d,e)
        o=inspect_origin591(d,e)
        b=t.key
        c=VariantKey589("B2",Strategy.SHORT,"B2/BASE")
        z=VariantKey589("B5",Strategy.SHORT,"B5/E_RECLAIM")
        s=VariantKey589("S6",Strategy.SHORT,"S6/BASE")
        s4=VariantKey589("S4",Strategy.SHORT,"S4/E_BOS_DOWN")
        self.assertEqual(_specific594((s4,s),{s}),s)
        self.assertIsNone(_specific594((s4,s),set()))
        self.assertIsNone(_specific594((b,c,z),{z}))
        self.assertIsNone(_specific594((b,c),{b}))
        for f in (_select594,_conflicts595):
            def invoke(ev,tr):
                return f(ev,tr,()) if f is _select594 else f(ev,tr)
            with self.assertRaises(ValueError):
                invoke((e,),(t,t))
            with self.assertRaises(ValueError):
                invoke((),(t,))
        sell=replace(e,private_variant=replace(e.private_variant,key=s))
        rows=d.snapshots_for(e.rf_frame)
        other=next(x.selected for x in rows if x.selected is not None and
                   x.selected.market_bar_key!=t.private_bar.market_bar_key)
        self.assertEqual(_conflicts595((e,sell),(t,replace(t,key=s,private_bar=other)))[0].reason,
                         "DISTINCT_TRIGGER_TIMES_NO_TRADE")
        ideas=(TradeIdea592((b,),o),TradeIdea592((c,),None),TradeIdea592((z,),None),TradeIdea592((s,),None))
        selections=(CandidateSelection594((b,c),b,(c,),"fixture"),
                    CandidateSelection594((c,z),None,(),"fixture"),
                    CandidateSelection594((s,),None,(),"fixture"))
        self.assertEqual(_components598(ideas,selections,Strategy.SHORT),(frozenset((b,c,z)),))

    def test_profile_guard_and_missing_portfolio_proof(self):
        from swing_trading.position_risk596 import _portfolio_proof598, _portfolio_terms598, _exposure598
        d,p,v=fixture587()
        req=BaselinePreviewRequest375("B8",Strategy.SHORT,v,B8StrictPlan588(p))
        conf=profile((req,))
        with self.assertRaises(ValueError):
            evaluate_cross_zone598(d,mode="RESEARCH",profile=conf)
        with self.assertRaises(ValueError):
            evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,
                                   profile=replace(conf,configuration_sha256="0"*64))
        r=evaluate_cross_zone598(d,mode=EngineMode.RESEARCH,profile=conf)
        e=next(x for x in r.private_evidence if x.complete)
        b=AggregateBudget598(Strategy.SHORT,p.portfolio.currency_policy,D(1),D(10000),
                              D(160),D(0),D(".2"),d.as_of_utc,0)
        incomplete=replace(e,completed_phases=())
        self.assertIsNone(_portfolio_proof598(incomplete))
        no_req=replace(e,private_variant=replace(e.private_variant,private_request=None))
        self.assertIsNone(_portfolio_terms598(no_req))
        self.assertIsNone(_exposure598(no_req,b))
        no_plan=replace(e,private_variant=replace(e.private_variant,private_request=replace(req,plan=object())))
        self.assertIsNone(_portfolio_terms598(no_plan))

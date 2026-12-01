"""§588 cumulative B8 candidate evidence, no executable action."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from swing_trading.b8_causal_execution579 import B8StrictPlan588, inspect_b8_strict588_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeEnginePreview385
from test_b8_portfolio587 import fixture587
from test_b8_base415 import run


class B8Strict588Tests(unittest.TestCase):
    def test_both_variants_frames_and_strategies(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            for strategy in Strategy:
                for tod in (False,True):
                    d,p,v=fixture587(tf,strategy,tod)
                    row,s=run(d,B8StrictPlan588(p),strategy=strategy,variant=v)
                    a=row.private_preview.assessments
                    self.assertEqual(tuple(r.phase for r,_ in a),("R0","R_C","R_E","R_F"))
                    self.assertTrue(all(x.candidate_evidence_complete for _,x in a),str(a))
                    self.assertTrue(all(not x["action_eligible"] for x in s["phases"]))
                    self.assertNotIn("private_ingredient",json.dumps(s))

    def test_missing_budget_evidence_and_wrong_route(self):
        d,p,v=fixture587()
        a=run(d,p,variant=v)[0].private_preview.assessments
        for q in (replace(a[-1][1],private_portfolio=None),replace(a[-1][1],private_prior=None)):
            with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",
                       return_value=RangeEnginePreview385(a[:-1]+((a[-1][0],q),))):
                result=inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))
                self.assertFalse(result.assessments[-1][1].candidate_evidence_complete)
        with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",
                   return_value=RangeEnginePreview385(a[::-1])):
            with self.assertRaises(ValueError):
                inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))

    def test_explicit_configuration_rejections(self):
        from swing_trading import b8_causal_execution579 as b
        from swing_trading.range_baseline_preview385 import RangeState385
        from decimal import Decimal as D
        d,p,v=fixture587()
        l=p.prior
        st=l.prior
        g=st.prior
        session=g.prior
        entry=session.prior
        risk=entry.prior
        market=risk.prior
        bound=market.prior
        cases=((b.inspect_b8_bound579_preview, bound),
               (b.inspect_b8_market580_preview,market),
               (b.inspect_b8_risk581_preview,risk),
               (b.inspect_b8_entry582_preview,entry),
               (b.inspect_b8_session583_preview,session),
               (b.inspect_b8_grid584_preview,g),
               (b.inspect_b8_settlement585_preview,st),
               (b.inspect_b8_liquidity586_preview,l),
               (b.inspect_b8_portfolio587_preview,p))
        for fn,plan in cases:
            for bad in (None,replace(plan,prior=None)):
                with self.subTest(fn=fn.__name__,bad=bad is None):
                    with self.assertRaises(ValueError):
                        fn(d,strategy=Strategy.SHORT,variant_id=v,plan=bad)
        for q in (replace(bound,policy_version=""),replace(bound,known_at_utc=None),
                  replace(bound,prior=replace(bound.prior,rf=None)),
                  replace(bound,prior=replace(bound.prior,near=None)),
                  replace(bound,prior=replace(bound.prior,early=None))):
            with self.assertRaises(ValueError):
                b.inspect_b8_bound579_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=q)
        for kw in (dict(policy_version=""),dict(known_at_utc=None),dict(atr_start=True),
                   dict(atr_stop=513),dict(strategy="SHORT"),dict(buy_fee_rate=D(1))):
            with self.assertRaises(ValueError):
                b.inspect_b8_risk581_preview(d,strategy=Strategy.SHORT,variant_id=v,
                                            plan=replace(risk,terms=replace(risk.terms,**kw)))
        for kw in (dict(policy_version=""),dict(known_at_utc=None),dict(candidate_max_extension_atr=D(-1))):
            with self.assertRaises(ValueError):
                b.inspect_b8_entry582_preview(d,strategy=Strategy.SHORT,variant_id=v,
                                             plan=replace(entry,terms=replace(entry.terms,**kw)))
        for q in (B8StrictPlan588(None),None):
            with self.assertRaises(ValueError):
                inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=q)
        with self.assertRaises(ValueError):
            inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id="B8/UNKNOWN",plan=B8StrictPlan588(p))

    def test_bound_phase_replay_and_missing_witnesses(self):
        from swing_trading import b8_causal_execution579 as b
        from swing_trading.range_baseline_preview385 import RangeState385
        from swing_trading.b8_base_preview415 import B8State415
        from test_b8_bound579 import fixture579
        from decimal import Decimal as D
        d,p,v=fixture579()
        a=b.inspect_b8_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=p.prior).assessments
        proofs=tuple(q for _,q in a)
        for i in range(4):
            q=list(proofs)
            q[i]=replace(q[i],state=B8State415.NONMATCH)
            self.assertIs(b._bind579(d,p,v,tuple(q)).state,RangeState385.BLOCKED)
        for kw in (dict(rs=None),dict(band=None),dict(band=replace(proofs[0].band,state="BLOCKED"))):
            self.assertIs(b._bind579(d,p,v,(replace(proofs[0],**kw),)+proofs[1:]).state,RangeState385.MISSING)
        for kw in (dict(rs=None),dict(rvol=None),dict(rvol_candidate_match=False)):
            self.assertIs(b._bind579(d,p,v,proofs[:-1]+(replace(proofs[-1],**kw),)).state,RangeState385.MISSING)
        self.assertIs(b._bind579(d,replace(p,early_event_id=p.rf_event_id),v,proofs).state,RangeState385.BLOCKED)
        for i in range(4):
            with patch("swing_trading.b8_causal_execution579.inspect_b8_preview",return_value=b.B8Preview415(a[:i]+a[i+1:])):
                with self.assertRaises(ValueError):
                    b.inspect_b8_bound579_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=p)
        with patch("swing_trading.b8_causal_execution579.inspect_b8_preview",return_value=b.B8Preview415(a[:-1]+((a[-1][0],None),))):
            with self.assertRaises(ValueError):
                b.inspect_b8_bound579_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=p)
        with patch("swing_trading.b8_causal_execution579._bars579",return_value=None):
            self.assertIs(b._bind579(d,p,v,proofs).state,RangeState385.BLOCKED)
        with patch("swing_trading.b8_causal_execution579.sequence516",return_value=None):
            self.assertIs(b._bind579(d,p,v,proofs).state,RangeState385.BLOCKED)
        self.assertIs(b._bind579(d,p,v,(replace(proofs[0],private_resistance=D(99)),)+proofs[1:]).state,RangeState385.NONMATCH)

    def test_risk_entry_and_execution_fail_closed(self):
        from swing_trading import b8_causal_execution579 as b
        from swing_trading.range_baseline_preview385 import RangeState385
        from datetime import timedelta
        from decimal import Decimal as D
        d,p,v=fixture587()
        result=b.inspect_b8_portfolio587_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=p).assessments[-1][1]
        liquid=result.private_prior
        settled=liquid.private_prior
        grid=settled.private_prior
        session=grid.private_prior
        entry=session.private_prior
        risk=entry.private_prior
        market=risk.private_prior
        bound=market.private_prior
        lp=p.prior
        sp=lp.prior
        gp=sp.prior
        sep=gp.prior
        ep=sep.prior
        rp=ep.prior
        mp=rp.prior
        for kw in (dict(state=RangeState385.NONMATCH),dict(private_r0_bar=None),dict(private_rf_bar=None)):
            self.assertIs(b._market580(d,mp,replace(bound,**kw)).state,RangeState385.BLOCKED)
        with patch("swing_trading.b8_causal_execution579._market506",side_effect=[market.private_r0_market,replace(market.private_rf_market,state=b.S1State439.NONMATCH)]):
            self.assertIs(b._market580(d,mp,bound).state,RangeState385.NONMATCH)
        late=replace(rp.terms,known_at_utc=bound.private_rf_bar.market_bar_key.bar_start_utc+timedelta(seconds=1))
        self.assertIs(b._risk581(d,replace(rp,terms=late),Strategy.SHORT,market).state,RangeState385.BLOCKED)
        for kw in (dict(private_pivot=None),dict(private_floor=None),dict(private_rf_bar=None)):
            self.assertIs(b._risk581(d,rp,Strategy.SHORT,replace(market,private_prior=replace(bound,**kw))).state,RangeState385.BLOCKED)
        with patch("swing_trading.b8_causal_execution579.inspect_target_d1_atr",return_value=None):
            self.assertIs(b._risk581(d,rp,Strategy.SHORT,market).state,RangeState385.BLOCKED)
        for stop,target in ((D(0),D(22)),(D(17),D(22)),(D(8),D(16))):
            self.assertIs(b._net581(rp.terms,market,D(17),D(4),stop,target).state,RangeState385.NONMATCH)
        high_cost=replace(rp.terms,buy_fee_rate=D(".9"),sell_fee_rate=D(".9"))
        self.assertIs(b._net581(high_cost,market,D(17),D(4),D(8),D(22)).state,RangeState385.NONMATCH)
        for field in ("private_stop","private_target","private_atr","private_entry_factor","private_exit_factor"):
            self.assertIs(b._entry582(ep,replace(risk,**{field:None})).state,RangeState385.BLOCKED)
        for field in ("private_atr","private_entry_factor","private_exit_factor"):
            self.assertIs(b._entry582(ep,replace(risk,**{field:D(0)})).state,RangeState385.BLOCKED)
        self.assertIs(b._entry582(ep,replace(risk,private_reference=D(999))).state,RangeState385.BLOCKED)
        self.assertIs(b._entry582(ep,replace(risk,state=RangeState385.DISTANCE)).state,RangeState385.DISTANCE)
        self.assertIs(b._session583(d,sep,replace(entry,state=RangeState385.NONMATCH)).state,RangeState385.BLOCKED)
        with self.assertRaises(ValueError):
            b._session583(d,replace(sep,target_index=True),entry)
        with patch("swing_trading.b8_causal_execution579.eligible516",return_value=None):
            self.assertIs(b._session583(d,sep,entry).state,RangeState385.BLOCKED)
        with patch("swing_trading.b8_causal_execution579.sequence516",return_value=None):
            self.assertIs(b._session583(d,sep,entry).state,RangeState385.BLOCKED)
        for state in (b.S1State439.MISSING,b.S1State439.BLOCKED):
            with patch("swing_trading.b8_causal_execution579.history516",return_value=(None,state)):
                self.assertIs(b._session583(d,sep,entry).state,RangeState385(state.value))
        self.assertIs(b._grid584(gp,replace(session,state=RangeState385.BLOCKED)).state,RangeState385.BLOCKED)
        for field in ("private_stop","private_target","private_atr"):
            broken=replace(session,private_prior=replace(entry,private_prior=replace(risk,**{field:None})))
            self.assertIs(b._grid584(gp,broken).state,RangeState385.BLOCKED)
        self.assertIs(b._grid584(gp,replace(session,private_prior=replace(entry,private_max_entry=None))).state,RangeState385.BLOCKED)
        self.assertIs(b._settle585(sp,replace(grid,state=RangeState385.BLOCKED),Strategy.SHORT).state,RangeState385.BLOCKED)
        self.assertIs(b._liquid586(d,lp,replace(settled,state=RangeState385.BLOCKED),Strategy.SHORT).state,RangeState385.BLOCKED)
        self.assertIs(b._portfolio587(p,replace(liquid,state=RangeState385.NONMATCH),Strategy.SHORT).state,RangeState385.NONMATCH)
        for q in (replace(liquid,private_liquidity=None),replace(liquid,private_prior=replace(settled,private_settlement=None)),
                  replace(liquid,private_prior=replace(settled,private_prior=replace(grid,private_risk=None)))):
            self.assertIs(b._portfolio587(p,q,Strategy.SHORT).state,RangeState385.BLOCKED)

    def test_strict_rejects_corrupt_chain_and_phase_scope(self):
        from swing_trading import b8_causal_execution579 as b
        from swing_trading.range_baseline_preview385 import RangeState385
        from decimal import Decimal as D
        d,p,v=fixture587()
        a=b.inspect_b8_portfolio587_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=p).assessments
        final=a[-1][1]
        self.assertTrue(b._final588(final))
        self.assertFalse(b._final588(None))
        self.assertFalse(b._final588(replace(final,private_portfolio=replace(final.private_portfolio,candidate_match=False))))
        l=final.private_prior
        st=l.private_prior
        g=st.private_prior
        for kw in (dict(private_risk=None),dict(private_risk=replace(g.private_risk,private_reference=D(999))),
                   dict(private_risk=replace(g.private_risk,private_stop=D(999)))):
            broken=replace(final,private_prior=replace(l,private_prior=replace(st,private_prior=replace(g,**kw))))
            self.assertFalse(b._final588(broken))
        for kw in (dict(zone_id="B7"),dict(strategy=Strategy.SWING),dict(variant_id="wrong"),dict(selected_frame=Timeframe.M5)):
            with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",
                       return_value=RangeEnginePreview385(a[:-1]+((replace(a[-1][0],**kw),final),))):
                with self.assertRaises(ValueError):
                    inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))
        for i,kw in ((0,dict(rs=None)),(0,dict(band=None)),(1,dict(distance_atr=None))):
            q=list(a)
            q[i]=(q[i][0],replace(q[i][1],**kw))
            with patch("swing_trading.b8_causal_execution579.inspect_b8_portfolio587_preview",return_value=RangeEnginePreview385(tuple(q))):
                r=inspect_b8_strict588_preview(d,strategy=Strategy.SHORT,variant_id=v,plan=B8StrictPlan588(p))
                self.assertFalse(r.assessments[i][1].candidate_evidence_complete)
                self.assertIs(r.assessments[i][1].state,RangeState385.MISSING)
                self.assertFalse(r.assessments[-1][1].candidate_evidence_complete)

"""§569 strict candidate chain; missing trend never promoted."""
from dataclasses import replace
from decimal import Decimal as D
from datetime import timedelta
import json
import unittest
from unittest.mock import patch

from swing_trading.b6_baseline_preview387 import B6TrendPlan390
from swing_trading.b6_strict569 import B6StrictPlan569, inspect_b6_strict569_preview
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeEnginePreview385, RangeState385
from test_b6_baseline_preview387 import evaluate
from test_b6_portfolio568 import fixture568
from test_b6_rc_dryup400 import witnesses as dryup_witnesses
from swing_trading.causal_indicators import VolumeBasis, VolumeBasisWitness
from test_causal_indicators import make_bar, snap
from test_causal_trend_candidate382 import fixture as trend_fixture
from test_s2_rally449 import alter


def with_trend569(strategy=Strategy.SHORT, direction=1):
    data,p,v=fixture568(strategy=strategy)
    rows=data.snapshots_for(Timeframe.D1)
    begin=rows[0].market_bar_key.bar_start_utc-timedelta(days=60)
    prefix=tuple(snap(make_bar(56900+i,start=begin+timedelta(days=i),
        open_price=s.selected.open,high=s.selected.high,low=s.selected.low,
        close=s.selected.close)) for i,s in enumerate(trend_fixture(direction)))
    n=len(prefix)
    liquid=p.prior
    settled=liquid.prior
    session=settled.prior
    entry=session.prior
    risk=entry.prior
    volume=risk.prior
    g=volume.prior
    highs,lows=((10,30),(20,40)) if direction>0 else ((20,40),(10,30))
    trend=B6TrendPlan390(10,highs,lows,1,1,TiePolicy.STRICT_V1)
    g=replace(g,d1_start=g.d1_start+n,d1_stop=g.d1_stop+n,
        atr_start=g.atr_start+n,atr_stop=g.atr_stop+n,r0=trend,
        rf=replace(g.rf,breakout_index=g.rf.breakout_index+n))
    risk=replace(risk,prior=replace(volume,prior=g),
        terms=replace(risk.terms,atr_start=risk.terms.atr_start+n,atr_stop=risk.terms.atr_stop+n),
        resistance_start=risk.resistance_start+n,resistance_index=risk.resistance_index+n)
    session=replace(session,prior=replace(entry,prior=risk),
        target_index=session.target_index+n,d1_stop=session.d1_stop+n)
    settled=replace(settled,prior=session)
    liquid=replace(liquid,prior=settled,
        liquidity=replace(liquid.liquidity,start=liquid.liquidity.start+n,stop=liquid.liquidity.stop+n))
    return alter(data,Timeframe.D1,prefix+rows),replace(p,prior=liquid),v


def compression_trend569(strategy=Strategy.SHORT):
    data,p,v=fixture568(strategy=strategy,compression=True)
    original=data.snapshots_for(Timeframe.D1)
    begin=original[15].market_bar_key.bar_start_utc-timedelta(days=60)
    prefix=tuple(snap(make_bar(57000+i,start=begin+timedelta(days=i),
        open_price=s.selected.open*D(".75"),
        # Preserve the genuine rising trend and explicit near multiplier.
        # Give the last 15 fictional D1 candles sufficient true range
        # for a 0.5-price-unit approach to be within 0.25 ATR.
        high=max(s.selected.high*D(".75"),s.selected.close*D(".75")+D("1.5")) if i>=45 else s.selected.high*D(".75"),
        low=min(s.selected.low*D(".75"),s.selected.close*D(".75")-D("1.5")) if i>=45 else s.selected.low*D(".75"),
        close=s.selected.close*D(".75"),volume=200 if i>=58 else 100)) for i,s in enumerate(trend_fixture()))
    base=tuple(snap(replace(s.selected,volume=50)) for s in original[15:20])
    rows=prefix+base+original[20:]
    n=len(prefix)-15
    liquid=p.prior
    settled=liquid.prior
    session=settled.prior
    entry=session.prior
    risk=entry.prior
    volume=risk.prior
    g=volume.prior
    i=g.rf.breakout_index+n
    witness=tuple(VolumeBasisWitness(s.selected,VolumeBasis.RAW_MATCHED_SHARES,
        "fixture-regime","fixture-strict569-"+str(j),s.selected.verified_at_utc)
        for j,s in enumerate(rows[i-20:i+1]))
    g=replace(g,target_index=g.target_index+n,
        r0=B6TrendPlan390(10,(10,30),(20,40),1,1,TiePolicy.STRICT_V1),
        early=replace(g.early,atr_start=45,atr_stop=60),
        dryup=dryup_witnesses(rows[58:65],2,5),
        rf=replace(g.rf,breakout_index=i,volume=replace(g.rf.volume,witnesses=witness)))
    risk=replace(risk,prior=replace(volume,prior=g),
        terms=replace(risk.terms,atr_start=45,atr_stop=i),
        resistance_start=0,resistance_index=30)
    session=replace(session,prior=replace(entry,prior=risk),
        target_index=session.target_index+n,d1_stop=session.d1_stop+n)
    liquid=replace(liquid,prior=replace(settled,prior=session),
        liquidity=replace(liquid.liquidity,start=liquid.liquidity.start+n,stop=liquid.liquidity.stop+n))
    return alter(data,Timeframe.D1,rows),replace(p,prior=liquid),v


class B6Strict569Tests(unittest.TestCase):
    def test_complete_two_contractions_both_strategies(self):
        for strategy in Strategy:
            data,p,v=with_trend569(strategy)
            row,safe=evaluate(data,strategy=strategy,cfg=B6StrictPlan569(p),variant=v)
            a=row.private_preview.assessments
            self.assertEqual(tuple(r.phase for r,_ in a),("R0","R_C","R_E","R_F"))
            self.assertTrue(all(x.candidate_evidence_complete for _,x in a),[(r.phase,x.reason) for r,x in a])
            self.assertIs(a[2][1].state,RangeState385.DISTANCE)
            self.assertTrue(all(not x["action_eligible"] for x in safe["phases"]))
            self.assertNotIn("private_ingredient",json.dumps(safe))

    def test_complete_compression_with_explicit_dryup_both_strategies(self):
        for strategy in Strategy:
            data,p,v=compression_trend569(strategy)
            a,safe=evaluate(data,strategy=strategy,cfg=B6StrictPlan569(p),variant=v)
            self.assertTrue(all(x.candidate_evidence_complete for _,x in a.private_preview.assessments),
                            [(r.phase,x.reason) for r,x in a.private_preview.assessments])
            self.assertFalse(any(x["action_eligible"] for x in safe["phases"]))

    def test_compression_missing_or_nonmatching_dryup(self):
        from swing_trading.b6_strict569 import _base569
        from swing_trading.b6_baseline_preview387 import B6Ingredient387, B6State387
        from swing_trading.causal_volume_dryup399 import DryUpCandidate399
        data,p,v=compression_trend569()
        a=evaluate(data,cfg=p,variant=v)[0].private_preview.assessments
        rc=next(x for r,x in a if r.phase=="R_C")
        self.assertIs(type(rc),B6Ingredient387)
        self.assertIs(rc.state,B6State387.MATCH)
        self.assertTrue(_base569(rc,v))
        for bad in (None,DryUpCandidate399("fictional",D(2),False),
                    DryUpCandidate399("fictional",None,True)):
            self.assertFalse(_base569(replace(rc,dryup=bad),v))
        self.assertFalse(_base569(replace(rc,upper_pivot=None),v))

    def test_missing_context_both_variants_and_opposite_direction(self):
        for compression in (False,True):
            data,p,v=fixture568(compression=compression)
            a=inspect_b6_strict569_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=B6StrictPlan569(p)).assessments
            self.assertIs(a[0][1].state,RangeState385.MISSING)
            self.assertFalse(any(x.candidate_evidence_complete for _,x in a))
        data,p,v=with_trend569(direction=-1)
        a=inspect_b6_strict569_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=B6StrictPlan569(p)).assessments
        self.assertIs(a[0][1].state,RangeState385.NONMATCH)
        self.assertFalse(any(x.candidate_evidence_complete for _,x in a))

    def test_scope_order_and_missing_phase_fail_closed(self):
        data,p,v=with_trend569()
        a=evaluate(data,cfg=p,variant=v)[0].private_preview.assessments
        def inspect(items):
            with patch("swing_trading.b6_strict569.inspect_b6_portfolio568_preview",
                       return_value=RangeEnginePreview385(tuple(items))):
                return inspect_b6_strict569_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=B6StrictPlan569(p)).assessments
        for bad in (a[::-1],a+a[:1],((replace(a[0][0],zone_id="B5"),a[0][1]),)+a[1:]):
            with self.assertRaises(ValueError):
                inspect(bad)
        for i in range(4):
            result=inspect(a[:i]+a[i+1:])
            self.assertIs(result[i][1].state,RangeState385.MISSING)
            self.assertFalse(any(x.candidate_evidence_complete for _,x in result[i:]))
        result=inspect(a[:2]+((a[2][0],replace(a[2][1],approach=False)),)+a[3:])
        self.assertFalse(result[2][1].candidate_evidence_complete)
        self.assertFalse(result[3][1].candidate_evidence_complete)

    def test_execution_rejects_incomplete_proof(self):
        data,p,v=with_trend569()
        a=evaluate(data,cfg=p,variant=v)[0].private_preview.assessments
        proof=a[-1][1]
        for bad in (replace(proof,private_portfolio=None),replace(proof,private_prior=None)):
            with patch("swing_trading.b6_strict569.inspect_b6_portfolio568_preview",
                       return_value=RangeEnginePreview385(a[:-1]+((a[-1][0],bad),))):
                result=inspect_b6_strict569_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=B6StrictPlan569(p)).assessments
                self.assertIs(result[-1][1].state,RangeState385.MISSING)
                self.assertFalse(result[-1][1].candidate_evidence_complete)

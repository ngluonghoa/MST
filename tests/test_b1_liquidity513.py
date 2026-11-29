"""§513 fictional raw D1 liquidity with exact §512 predecessor."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b1_liquidity513 import B1LiquidityPlan513
from swing_trading.b1_rf_volume505 import B1VolumePlan505
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from swing_trading.unified_mode459 import EngineMode
from test_b1_session511 import fixture
from test_b1_settlement512 import bind as settle
from test_b1_major508 import MAJOR
from test_b1_market506 import proof
from test_b1_decline499 import run
from test_causal_indicators import snap
from test_s2_rally449 import alter


def _replace_witness(p,row):
    if type(p) is B1VolumePlan505:
        w=tuple(replace(x,candle=row) if x.candle.market_bar_key==row.market_bar_key else x
                for x in p.volume.witnesses)
        return replace(p,volume=replace(p.volume,witnesses=w))
    return replace(p,prior=_replace_witness(p.prior,row))


def bind(inputs,p,strategy=Strategy.SHORT,*,turnover=D(1000),**kw):
    i=p.target_index
    rows=inputs.snapshots_for(Timeframe.D1)
    r=replace(rows[i-1].selected,matched_value=turnover)
    inputs=alter(inputs,Timeframe.D1,rows[:i-1]+(snap(r),)+rows[i:])
    p=_replace_witness(p,r)
    terms=B8LiquidityPlan428(strategy,i-1,i,10,"fictional-share-value",D(1000),D(".1"))
    return inputs,B1LiquidityPlan513(settle(inputs,p,strategy),replace(terms,**kw))


class B1Liquidity513Tests(unittest.TestCase):
    def test_variants_strategies_modes(self):
        for early in ("B1/E_RECLAIM","B1/E_BOS_UP"):
            for major in (False,True):
                for strategy in Strategy:
                    inputs,p=bind(*fixture(early,major),strategy)
                    for mode in (EngineMode.RESEARCH,EngineMode.VALIDATION):
                        a,s=proof(inputs,p,MAJOR if major else early,strategy,mode)
                        r=a[-1][1]
                        self.assertIs(r.state,S1State439.MATCH)
                        self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
                        self.assertFalse(s["publication_allowed"])
                        self.assertNotIn("private_liquidity",json.dumps(s))
                        self.assertNotIn("fictional-share-value",json.dumps(s))

    def test_threshold_or_size_nonmatch(self):
        for kw in (dict(turnover=D(999)),dict(order_shares=10000)):
            inputs,p=bind(*fixture(),**kw)
            self.assertIs(proof(inputs,p)[0][-1][1].state,S1State439.NONMATCH)

    def test_missing_and_uncalibrated(self):
        for kw,state in ((dict(turnover=None),S1State439.MISSING),
                         (dict(candidate_min_mean_turnover=None),S1State439.DISTANCE)):
            inputs,p=bind(*fixture(),**kw)
            self.assertIs(proof(inputs,p)[0][-1][1].state,state)

    def test_stale_future_or_wrong_strategy(self):
        inputs,p=bind(*fixture())
        q=p.liquidity
        for x in (replace(q,start=q.start-1,stop=q.stop-1),
                  replace(q,stop=q.stop+1),replace(q,strategy=Strategy.SWING)):
            self.assertIs(proof(inputs,replace(p,liquidity=x))[0][-1][1].state,S1State439.BLOCKED)

    def test_invalid_policy_and_prior(self):
        inputs,p=bind(*fixture())
        for q in (replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,prior=p.prior.prior)):
            r,_=run(inputs,q)
            self.assertIsNone(r.private_preview)

    def test_settlement_nonmatch_not_bypassed(self):
        inputs,p=bind(*fixture())
        s=p.prior.settlement
        p=replace(p,prior=replace(p.prior,settlement=replace(s,instrument_id="wrong")))
        r=proof(inputs,p)[0][-1][1]
        self.assertIs(r.state,S1State439.BLOCKED)
        self.assertFalse(hasattr(r,"private_liquidity"))

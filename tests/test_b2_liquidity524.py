"""§524 fictional B2 raw D1 liquidity, not executable capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b2_liquidity524 import B2LiquidityPlan524
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_settlement523 import model523
from test_causal_indicators import snap
from test_s2_rally449 import alter


def model524(tf=Timeframe.M15,strategy=Strategy.SHORT,*,turnover=D(1000),**kw):
    inputs,p = model523(tf,strategy)
    rows = inputs.snapshots_for(Timeframe.D1)
    n = len(rows)
    inputs = alter(inputs,Timeframe.D1,rows[:-1]+(snap(replace(rows[-1].selected,matched_value=turnover)),))
    terms = B8LiquidityPlan428(strategy,n-1,n,10,"fictional-share-value",D(1000),D(".1"))
    return inputs,B2LiquidityPlan524(p,replace(terms,**kw))


class B2Liquidity524Tests(unittest.TestCase):
    def test_frames_strategies_boundary_and_redaction(self):
        for tf in (Timeframe.M15,Timeframe.H1):
            for strategy in Strategy:
                inputs,p = model524(tf,strategy)
                row,safe = run(inputs,p,strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state,S1State439.MATCH)
                self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
                self.assertEqual(r.private_liquidity.volume_fraction,D(".1"))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_liquidity",json.dumps(safe))

    def test_turnover_and_size_nonmatch(self):
        for kw in (dict(turnover=D(999)),dict(order_shares=11)):
            inputs,p = model524(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.NONMATCH)

    def test_missing_and_unapproved_threshold(self):
        for kw,state in ((dict(turnover=None),S1State439.MISSING),
                         (dict(candidate_min_mean_turnover=None),S1State439.DISTANCE)):
            inputs,p = model524(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,state)

    def test_stale_and_wrong_strategy(self):
        inputs,p = model524()
        q = p.liquidity
        for terms in (replace(q,start=q.start-1,stop=q.stop-1),replace(q,strategy=Strategy.SWING)):
            self.assertIs(run(inputs,replace(p,liquidity=terms))[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        q = replace(q,stop=q.stop+1)
        self.assertIs(run(inputs,replace(p,liquidity=q))[0].private_preview.assessments[-1][1].state,S1State439.MISSING)

    def test_prior_failure(self):
        inputs,p = model524()
        s = replace(p.prior.settlement,instrument_id="wrong")
        r = run(inputs,replace(p,prior=replace(p.prior,settlement=s)))[0].private_preview.assessments[-1][1]
        self.assertIs(r.state,S1State439.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_plan_and_units(self):
        inputs,p = model524()
        for q in (replace(p,prior=p.prior.prior),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            self.assertIsNone(run(inputs,q)[0].private_preview)

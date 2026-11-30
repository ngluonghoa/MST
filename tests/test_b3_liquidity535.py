"""§535 fictional B3 raw D1 liquidity, not executable capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b3_liquidity535 import B3LiquidityPlan535
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_range527 import run527 as run
from test_b3_settlement534 import model534
from test_causal_indicators import snap
from test_s2_rally449 import alter


def model535(tf=Timeframe.H1,strategy=Strategy.SHORT,variant="B3/E_BOS_UP",*,turnover=D(1000),**kw):
    inputs,p = model534(tf,strategy,variant)
    rows = inputs.snapshots_for(Timeframe.D1)
    n = len(rows) - (1 if tf is Timeframe.D1 else 0)
    inputs = alter(inputs,Timeframe.D1,rows[:n-1]+(snap(replace(rows[n-1].selected,matched_value=turnover)),)+rows[n:])
    terms = B8LiquidityPlan428(strategy,n-1,n,10,"fictional-share-value",D(1000),D(".1"))
    return inputs,B3LiquidityPlan535(p,replace(terms,**kw))


class B3Liquidity535Tests(unittest.TestCase):
    def test_frames_strategies_boundary_and_redaction(self):
        for tf in (Timeframe.H1,Timeframe.D1):
            for strategy in Strategy:
                inputs,p = model535(tf,strategy)
                row,safe = run(inputs,p,strategy=strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state,RangeState385.MATCH)
                self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
                self.assertEqual(r.private_liquidity.volume_fraction,D(".1"))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_liquidity",json.dumps(safe))

    def test_turnover_and_size_nonmatch(self):
        for kw in (dict(turnover=D(999)),dict(order_shares=11)):
            inputs,p = model535(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,RangeState385.NONMATCH)

    def test_missing_and_unapproved_threshold(self):
        for kw,state in ((dict(turnover=None),RangeState385.MISSING),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            inputs,p = model535(**kw)
            self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,state)

    def test_stale_and_wrong_strategy(self):
        inputs,p = model535()
        q = p.liquidity
        for terms in (replace(q,start=q.start-1,stop=q.stop-1),replace(q,strategy=Strategy.SWING)):
            self.assertIs(run(inputs,replace(p,liquidity=terms))[0].private_preview.assessments[-1][1].state,RangeState385.BLOCKED)
        q = replace(q,stop=q.stop+1)
        self.assertIs(run(inputs,replace(p,liquidity=q))[0].private_preview.assessments[-1][1].state,RangeState385.MISSING)

    def test_prior_failure(self):
        inputs,p = model535()
        s = replace(p.prior.settlement,instrument_id="wrong")
        r = run(inputs,replace(p,prior=replace(p.prior,settlement=s)))[0].private_preview.assessments[-1][1]
        self.assertIs(r.state,RangeState385.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_plan_and_units(self):
        inputs,p = model535()
        for q in (replace(p,prior=p.prior.prior),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            self.assertIsNone(run(inputs,q)[0].private_preview)

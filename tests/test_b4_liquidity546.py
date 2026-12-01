"""§546 fictional B4 raw D1 liquidity, not executable capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b4_liquidity546 import B4LiquidityPlan546
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_settlement545 import fixture545
from test_b4_risk542 import risk542
from test_b4_transition538 import evaluate
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture546(strategy=Strategy.SHORT, *, turnover=D(1000), **kw):
    inputs,p=fixture545(strategy)
    rows=inputs.snapshots_for(Timeframe.D1)
    n=len(rows)
    inputs=alter(inputs,Timeframe.D1,rows[:n-1]+(snap(replace(rows[n-1].selected,matched_value=turnover)),))
    terms=B8LiquidityPlan428(strategy,n-1,n,10,"fictional-share-value",D(1000),D(".1"))
    return inputs,B4LiquidityPlan546(p,replace(terms,**kw))


class B4Liquidity546Tests(unittest.TestCase):
    def test_strategies_boundary_and_redaction(self):
        for strategy in Strategy:
            inputs,p=fixture546(strategy)
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
            self.assertEqual(r.private_liquidity.volume_fraction,D(".1"))
            self.assertFalse(s["phases"][-1]["action_eligible"])
            self.assertNotIn("private_liquidity",json.dumps(s))

    def test_turnover_size_and_missing(self):
        for kw,state in ((dict(turnover=D(999)),RangeState385.NONMATCH),
                         (dict(order_shares=11),RangeState385.NONMATCH),
                         (dict(turnover=None),RangeState385.MISSING),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            inputs,p=fixture546(**kw)
            self.assertIs(risk542(inputs,p)[0].state,state)

    def test_stale_wrong_strategy_and_future(self):
        inputs,p=fixture546()
        q=p.liquidity
        for terms,state in ((replace(q,start=q.start-1,stop=q.stop-1),RangeState385.BLOCKED),
                            (replace(q,strategy=Strategy.SWING),RangeState385.BLOCKED),
                            (replace(q,stop=q.stop+1),RangeState385.MISSING)):
            self.assertIs(risk542(inputs,replace(p,liquidity=terms))[0].state,state)

    def test_prior_failure(self):
        inputs,p=fixture546()
        q=replace(p.prior.settlement,instrument_id="wrong")
        r=risk542(inputs,replace(p,prior=replace(p.prior,settlement=q)))[0]
        self.assertIs(r.state,RangeState385.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_config(self):
        inputs,p=fixture546()
        for q in (replace(p,prior=p.prior.prior),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            _,s=evaluate(inputs,q)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

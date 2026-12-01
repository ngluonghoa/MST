"""§559 fictional B5 raw D1 liquidity, not executable capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b5_liquidity559 import B5LiquidityPlan559
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_settlement558 import fixture558
from test_b5_support552 import rf552
from swing_trading.engine import evaluate_baseline_preview
from test_baseline_engine375 import request, row
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture559(strategy=Strategy.SHORT, *, turnover=D(1000), failed=False, **kw):
    inputs,p=fixture558(strategy,failed=failed)
    rows=inputs.snapshots_for(Timeframe.D1)
    n=len(rows)
    inputs=alter(inputs,Timeframe.D1,rows[:n-1]+(snap(replace(rows[n-1].selected,matched_value=turnover)),))
    terms=B8LiquidityPlan428(strategy,n-1,n,10,"fictional-share-value",D(1000),D(".1"))
    return inputs,B5LiquidityPlan559(p,replace(terms,**kw))


class B5Liquidity559Tests(unittest.TestCase):
    def test_strategies_boundary_and_redaction(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture559(strategy,failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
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
            inputs,p=fixture559(**kw)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_stale_wrong_strategy_and_future(self):
        inputs,p=fixture559()
        q=p.liquidity
        for terms,state in ((replace(q,start=q.start-1,stop=q.stop-1),RangeState385.BLOCKED),
                            (replace(q,strategy=Strategy.SWING),RangeState385.BLOCKED),
                            (replace(q,stop=q.stop+1),RangeState385.MISSING)):
            self.assertIs(rf552(inputs,replace(p,liquidity=terms))[0].state,state)

    def test_prior_failure(self):
        inputs,p=fixture559()
        q=replace(p.prior.settlement,instrument_id="wrong")
        r=rf552(inputs,replace(p,prior=replace(p.prior,settlement=q)))[0]
        self.assertIs(r.state,RangeState385.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_config(self):
        inputs,p=fixture559()
        for q in (replace(p,prior=p.prior.prior),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            result=evaluate_baseline_preview(inputs,requests=(request("B5",q,strategy=Strategy.SHORT,variant="B5/E_RECLAIM"),))
            self.assertIsNone(row(result,"B5",Strategy.SHORT).private_preview)
            s=next(x for x in result.safe_phase_summary()["zones"]
                   if x["zone_id"]=="B5" and x["strategy"]==Strategy.SHORT.value)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

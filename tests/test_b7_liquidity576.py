"""§576 B7 causal raw D1 liquidity; no executable order capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b7_liquidity576 import B7LiquidityPlan576, inspect_b7_liquidity576_preview
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_settlement575 import fixture575
from test_b7_bound570 import rf570
from test_b7_support_preview409 import run
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture576(*, choch=False, tf=Timeframe.M15, strategy=Strategy.SHORT, turnover=D(1000), **kw):
    data,p,variant=fixture575(choch=choch,tf=tf,strategy=strategy)
    rows=data.snapshots_for(Timeframe.D1)
    stop=p.prior.d1_stop
    original=rows[stop-1].selected
    revised=replace(original,matched_value=turnover)
    data=alter(data,Timeframe.D1,rows[:stop-1]+(snap(revised),)+rows[stop:])
    terms=B8LiquidityPlan428(strategy,stop-1,stop,10,"fictional-share-value",D(1000),D(".1"))
    return data,B7LiquidityPlan576(p,replace(terms,**kw)),variant


class B7Liquidity576Tests(unittest.TestCase):
    def test_both_variants_strategies_and_exact_boundary(self):
        for choch in (False,True):
            for strategy in Strategy:
                data,p,v=fixture576(choch=choch,strategy=strategy)
                r,s=rf570(data,p,v,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
                self.assertEqual(r.private_liquidity.volume_fraction,D(".1"))
                self.assertFalse(s["phases"][-1]["action_eligible"])
                self.assertNotIn("private_liquidity",json.dumps(s))

    def test_threshold_size_missing_and_no_default(self):
        for kw,state in ((dict(turnover=D(999)),RangeState385.NONMATCH),
                         (dict(order_shares=11),RangeState385.NONMATCH),
                         (dict(turnover=None),RangeState385.MISSING),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            data,p,v=fixture576(**kw)
            self.assertIs(rf570(data,p,v)[0].state,state)

    def test_stale_wrong_strategy_and_missing_window(self):
        data,p,v=fixture576()
        q=p.liquidity
        for terms,state in ((replace(q,start=q.start-1,stop=q.stop-1),RangeState385.BLOCKED),
                            (replace(q,strategy=Strategy.SWING),RangeState385.BLOCKED),
                            (replace(q,stop=q.stop+2),RangeState385.MISSING)):
            self.assertIs(rf570(data,replace(p,liquidity=terms),v)[0].state,state)

    def test_prior_failure(self):
        data,p,v=fixture576()
        q=replace(p.prior.settlement,instrument_id="wrong")
        r=rf570(data,replace(p,prior=replace(p.prior,settlement=q)),v)[0]
        self.assertIs(r.state,RangeState385.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_config(self):
        data,p,v=fixture576()
        for q in (replace(p,prior=None),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            with self.assertRaises(ValueError):
                inspect_b7_liquidity576_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=q)
            row,safe=run(data,q,strategy=Strategy.SHORT,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in safe["phases"]))

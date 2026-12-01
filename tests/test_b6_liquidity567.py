"""§567 B6 causal raw D1 liquidity; no executable order capacity."""
from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from swing_trading.b6_liquidity567 import B6LiquidityPlan567, inspect_b6_liquidity567_preview
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_settlement566 import fixture566
from test_b6_volume562 import rf562
from test_b6_baseline_preview387 import evaluate
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture567(*, compression=False, strategy=Strategy.SHORT, turnover=D(1000), **kw):
    data,p,variant=fixture566(compression=compression,strategy=strategy)
    rows=data.snapshots_for(Timeframe.D1)
    stop=p.prior.target_index
    original=rows[stop-1].selected
    revised=replace(original,matched_value=turnover)
    data=alter(data,Timeframe.D1,rows[:stop-1]+(snap(revised),)+rows[stop:])
    session=p.prior
    entry=session.prior
    risk=entry.prior
    volume=risk.prior
    g=volume.prior
    rf=g.rf
    vol=rf.volume
    witnesses=tuple(replace(w,candle=revised) if w.candle==original else w for w in vol.witnesses)
    g=replace(g,rf=replace(rf,volume=replace(vol,witnesses=witnesses)))
    p=replace(p,prior=replace(session,prior=replace(entry,prior=replace(risk,prior=replace(volume,prior=g)))))
    terms=B8LiquidityPlan428(strategy,stop-1,stop,25,"fictional-share-value",D(1000),D(".1"))
    return data,B6LiquidityPlan567(p,replace(terms,**kw)),variant


class B6Liquidity567Tests(unittest.TestCase):
    def test_both_variants_strategies_and_exact_boundary(self):
        for compression in (False,True):
            for strategy in Strategy:
                data,p,v=fixture567(compression=compression,strategy=strategy)
                r,s=rf562(data,p,v,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual(r.private_liquidity.mean_turnover,D(1000))
                self.assertEqual(r.private_liquidity.volume_fraction,D(".1"))
                self.assertFalse(s["phases"][-1]["action_eligible"])
                self.assertNotIn("private_liquidity",json.dumps(s))

    def test_threshold_size_missing_and_no_default(self):
        for kw,state in ((dict(turnover=D(999)),RangeState385.NONMATCH),
                         (dict(order_shares=26),RangeState385.NONMATCH),
                         (dict(turnover=None),RangeState385.MISSING),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            data,p,v=fixture567(**kw)
            self.assertIs(rf562(data,p,v)[0].state,state)

    def test_stale_wrong_strategy_and_missing_window(self):
        data,p,v=fixture567()
        q=p.liquidity
        for terms,state in ((replace(q,start=q.start-1,stop=q.stop-1),RangeState385.BLOCKED),
                            (replace(q,strategy=Strategy.SWING),RangeState385.BLOCKED),
                            (replace(q,stop=q.stop+2),RangeState385.MISSING)):
            self.assertIs(rf562(data,replace(p,liquidity=terms),v)[0].state,state)

    def test_prior_failure(self):
        data,p,v=fixture567()
        q=replace(p.prior.settlement,instrument_id="wrong")
        r=rf562(data,replace(p,prior=replace(p.prior,settlement=q)),v)[0]
        self.assertIs(r.state,RangeState385.BLOCKED)
        self.assertIsNone(r.private_liquidity)

    def test_invalid_config(self):
        data,p,v=fixture567()
        for q in (replace(p,prior=None),replace(p,liquidity=replace(p.liquidity,order_shares=True)),
                  replace(p,liquidity=replace(p.liquidity,units_policy=""))):
            with self.assertRaises(ValueError):
                inspect_b6_liquidity567_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=q)
            row,safe=evaluate(data,strategy=Strategy.SHORT,cfg=q,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in safe["phases"]))

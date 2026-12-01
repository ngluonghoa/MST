"""§571 fictional B7 benchmark lineage and no implicit defaults."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b1_market506 import B1MarketWindow506
from swing_trading.b7_market571 import B7MarketPlan571
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b1_market506 import benchmark
from test_b7_bound570 import fixture570,rf570
from test_b7_support_preview409 import run


def fixture571(*,choch=False,tf=Timeframe.M15,threshold=D(0),end=D(11)):
    data,p,v=fixture570(choch=choch,tf=tf)
    stop=p.prior.trend.r0.stop
    rows=data.snapshots_for(Timeframe.D1)[stop-3:stop]
    bench=tuple(benchmark(s.selected,x) for s,x in zip(rows,(D(10),D(10),end)))
    window=B1MarketWindow506("fixture-b1-market","fictional-b7-market",stop-3,stop,bench,threshold)
    return data,B7MarketPlan571(p,window,window),v


class B7Market571Tests(unittest.TestCase):
    def test_both_variants_frames_strategies(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture571(choch=choch,tf=tf)
                    r,s=rf570(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_r0_market.private_market_return,D(".1"))
                    self.assertEqual(r.private_rf_market,r.private_r0_market)
                    self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_default_or_falling_market(self):
        for kw,state in ((dict(threshold=None),RangeState385.DISTANCE),(dict(end=D(9)),RangeState385.NONMATCH)):
            data,p,v=fixture571(**kw)
            self.assertIs(rf570(data,p,v)[0].state,state)

    def test_changed_policy_and_wrong_scope(self):
        data,p,v=fixture571()
        for m in (replace(p.rf,policy_version="changed"),
                  replace(p.rf,benchmark_id="wrong"),
                  replace(p.rf,stock_start=p.rf.stock_start-1,stock_stop=p.rf.stock_stop-1)):
            self.assertIs(rf570(data,replace(p,rf=m),v)[0].state,RangeState385.BLOCKED)

    def test_missing_prior_and_invalid_plan(self):
        data,p,v=fixture571()
        self.assertIs(rf570(data,replace(p,prior=replace(p.prior,rf_event_id="wrong")),v)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,r0=replace(p.r0,benchmark_rows=()))):
            row,s=run(data,q,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in s["phases"]))

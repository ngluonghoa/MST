"""§580 B8 explicit aligned market candidate (not market approval)."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b1_market506 import B1MarketWindow506
from swing_trading.b8_causal_execution579 import B8MarketPlan580, inspect_b8_market580_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import PriceBasis, Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_bound579 import fixture579
from test_b8_dual_basis434 import rekey


def fixture580(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    data,p,v=fixture579(tf,strategy,tod)
    def window(rs):
        bench=tuple(rekey(s.selected,PriceBasis.RAW,"fixture-market-raw") for s in rs.benchmark_rows)
        return B1MarketWindow506(rs.benchmark_id,"fixture-market-v1",rs.stock_start,rs.stock_stop,bench,D("-.5"))
    return data,B8MarketPlan580(p,window(p.prior.rs),window(p.prior.rf.rs)),v


def result580(data,p,v,strategy=Strategy.SHORT):
    return inspect_b8_market580_preview(data,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Market580Tests(unittest.TestCase):
    def test_both_frames(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            d,p,v=fixture580(tf)
            r=result580(d,p,v)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertLess(r.private_rf_market.private_market_return,D(0))

    def test_no_default_and_market_nonmatch(self):
        d,p,v=fixture580()
        for k,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            self.assertIs(result580(d,replace(p,r0=replace(p.r0,candidate_min_return=k)),v).state,state)

    def test_market_lineage(self):
        d,p,v=fixture580()
        self.assertIs(result580(d,replace(p,rf=replace(p.rf,policy_version="other")),v).state,RangeState385.BLOCKED)

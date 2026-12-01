"""§586 exact latest raw D1 liquidity window, synthetic only."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b8_causal_execution579 import B8LaterLiquidityPlan586, inspect_b8_liquidity586_preview
from swing_trading.b8_liquidity428 import B8LiquidityPlan428
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_settlement585 import fixture585
from test_b8_full_base436 import _replace_bucket
from test_causal_indicators import snap


def fixture586(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    d,p,v=fixture585(tf,strategy,tod)
    grid=p.prior
    session=grid.prior
    entry=session.prior
    risk=entry.prior
    market=risk.prior
    bound=market.prior
    g=bound.prior
    if tf is Timeframe.D1:
        rows=d.snapshots_for(tf)
        i=g.rf.breakout_index
        rf=snap(replace(rows[i].selected,matched_value=D(1000)))
        d=_replace_bucket(d,tf,rows[:i]+(rf,)+rows[i+1:])
        vol=g.rf.volume
        vol=replace(vol,witnesses=vol.witnesses[:-1]+(replace(vol.witnesses[-1],candle=rf.selected),))
        g=replace(g,rf=replace(g.rf,volume=vol))
        bound=replace(bound,prior=g)
        market=replace(market,prior=bound)
        risk=replace(risk,prior=market)
        entry=replace(entry,prior=risk)
        session=replace(session,prior=entry)
        grid=replace(grid,prior=session)
        p=replace(p,prior=grid)
    stop=session.d1_stop
    liquid=B8LiquidityPlan428(strategy,stop-3,stop,10,"fixture-later-shares",D(1000),D(".1"))
    return d,B8LaterLiquidityPlan586(p,liquid),v


def result586(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_liquidity586_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Liquidity586Tests(unittest.TestCase):
    def test_latest_both_frames(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            d,p,v=fixture586(tf)
            r=result586(d,p,v)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertLessEqual(r.private_liquidity.volume_fraction,D(".1"))

    def test_no_default_and_stale_window(self):
        d,p,v=fixture586()
        l=p.liquidity
        self.assertIs(result586(d,replace(p,liquidity=replace(l,candidate_min_mean_turnover=None)),v).state,RangeState385.DISTANCE)
        self.assertIs(result586(d,replace(p,liquidity=replace(l,start=l.start-1,stop=l.stop-1)),v).state,RangeState385.BLOCKED)

    def test_size_exceeds_liquidity(self):
        d,p,v=fixture586()
        self.assertIs(result586(d,replace(p,liquidity=replace(p.liquidity,order_shares=1000)),v).state,RangeState385.NONMATCH)

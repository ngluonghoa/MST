"""§587 same size and later-price budget, no account authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b8_causal_execution579 import B8LaterPortfolioPlan587, inspect_b8_portfolio587_preview
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_liquidity586 import fixture586


def fixture587(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    d,p,v=fixture586(tf,strategy,tod)
    target=d.snapshots_for(tf)[p.prior.prior.prior.target_index].selected
    budget=B8PortfolioPlan429(target.market_bar_key.instrument_id,strategy,target.verified_at_utc,60,
        "fixture-currency",D(1),D(10000),D(160),D(0),D(".1"),D(".2"))
    return d,B8LaterPortfolioPlan587(p,budget),v


def result587(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_portfolio587_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Portfolio587Tests(unittest.TestCase):
    def test_same_size_and_later_close(self):
        d,p,v=fixture587()
        r=result587(d,p,v)
        self.assertIs(r.state,RangeState385.MATCH,r.reason)
        self.assertEqual(r.private_portfolio.cash_required,D(160))
        self.assertFalse(r.private_portfolio.action_eligible)

    def test_budget_and_clock(self):
        d,p,v=fixture587()
        for kw,state in ((dict(available_cash=D("159.99")),RangeState385.NONMATCH),
            (dict(known_at_utc=p.portfolio.known_at_utc+timedelta(seconds=1)),RangeState385.BLOCKED),
            (dict(strategy=Strategy.SWING),RangeState385.BLOCKED)):
            self.assertIs(result587(d,replace(p,portfolio=replace(p.portfolio,**kw)),v).state,state)

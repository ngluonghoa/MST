"""§584 later candidate grid and recalculated net risk."""
from dataclasses import replace
from decimal import Decimal as D
import unittest

from swing_trading.b8_causal_execution579 import B8GridPlan584, inspect_b8_grid584_preview
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_session583 import fixture583


def fixture584(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False,price=D(16)):
    d,p,v=fixture583(tf,strategy,tod,price)
    k=d.snapshots_for(tf)[p.target_index].market_bar_key
    band=B8PriceBand426(k.instrument_id,k.exchange,k.calendar_version,k.session_period_id,
                       "fixture-later-band",k.bar_start_utc,D(7),D(30),D(1))
    return d,B8GridPlan584(p,band),v


def result584(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_grid584_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Grid584Tests(unittest.TestCase):
    def test_later_risk_not_signal_close(self):
        d,p,v=fixture584()
        r=result584(d,p,v)
        self.assertIs(r.state,RangeState385.MATCH,r.reason)
        self.assertEqual(r.private_risk.private_reference,D(16))
        self.assertEqual(r.private_risk.private_stop,r.private_prior.private_prior.private_prior.private_stop)

    def test_wrong_grid_and_chase(self):
        d,p,v=fixture584()
        self.assertIs(result584(d,replace(p,band=replace(p.band,session_period_id="wrong")),v).state,RangeState385.BLOCKED)
        d,p,v=fixture584(price=D(19))
        self.assertIs(result584(d,p,v).state,RangeState385.NONMATCH)

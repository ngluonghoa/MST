"""§585 B8 settlement measured from later candidate, not RF."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b8_causal_execution579 import B8LaterSettlementPlan585, inspect_b8_settlement585_preview
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from swing_trading.session_calendar import TradingSession, SessionType
from test_b8_grid584 import fixture584


def fixture585(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    d,p,v=fixture584(tf,strategy,tod)
    target=d.snapshots_for(tf)[p.prior.target_index].selected
    k=target.market_bar_key
    entry=target.verified_at_utc+timedelta(days=1)
    release=entry+timedelta(days=4)
    def session(t,name):
        return TradingSession(k.exchange,t.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date(),
            name,SessionType.CONTINUOUS,t,t+timedelta(hours=1),k.calendar_version,"fixture","fixture",True)
    settlement=B8SettlementPlan427(k.instrument_id,strategy,"fixture-later-settle",target.verified_at_utc,
        session(entry,"entry"),session(release,"release"),entry,release,release)
    return d,B8LaterSettlementPlan585(p,settlement),v


def result585(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_settlement585_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Settlement585Tests(unittest.TestCase):
    def test_later_scope(self):
        for strategy in Strategy:
            d,p,v=fixture585(strategy=strategy)
            r=result585(d,p,v,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertFalse(r.private_settlement.action_eligible)

    def test_exit_before_release_and_strategy(self):
        d,p,v=fixture585()
        s=p.settlement
        self.assertIs(result585(d,replace(p,settlement=replace(s,required_exit_from_utc=s.externally_supplied_release_utc-timedelta(days=1))),v).state,RangeState385.NONMATCH)
        self.assertIs(result585(d,replace(p,settlement=replace(s,strategy=Strategy.SWING)),v).state,RangeState385.BLOCKED)

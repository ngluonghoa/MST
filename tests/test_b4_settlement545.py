"""§545 fictional strategy-scoped settlement, never a fill."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b4_settlement545 import B4SettlementPlan545
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.session_calendar import TradingSession, SessionType
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_session544 import fixture544
from test_b4_risk542 import risk542
from test_b4_transition538 import evaluate


def fixture545(strategy=Strategy.SHORT):
    inputs,p=fixture544(strategy)
    row=inputs.snapshots_for(p.prior.prior.prior.timeframe)[p.target_index].selected
    k=row.market_bar_key
    entry=row.verified_at_utc+timedelta(days=1)
    release=entry+timedelta(days=4)
    def session(t,name):
        return TradingSession(k.exchange,t.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date(),
            name,SessionType.CONTINUOUS,t,t+timedelta(hours=1),k.calendar_version,
            "fictional-rule","fictional-source",True)
    s=B8SettlementPlan427(k.instrument_id,strategy,"fictional-policy",row.verified_at_utc,
        session(entry,"entry"),session(release,"release"),entry,release,release)
    return inputs,B4SettlementPlan545(p,s)


class B4Settlement545Tests(unittest.TestCase):
    def test_both_strategies(self):
        for strategy in Strategy:
            inputs,p=fixture545(strategy)
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertTrue(r.private_settlement.candidate_match)
            self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_required_exit_before_release(self):
        inputs,p=fixture545()
        q=replace(p.settlement,required_exit_from_utc=p.settlement.hypothetical_entry_utc+timedelta(hours=1))
        self.assertIs(risk542(inputs,replace(p,settlement=q))[0].state,RangeState385.NONMATCH)

    def test_wrong_scope_and_policy_clock(self):
        inputs,p=fixture545()
        for q in (replace(p.settlement,instrument_id="wrong"),replace(p.settlement,strategy=Strategy.SWING),
                  replace(p.settlement,known_at_utc=p.settlement.hypothetical_entry_utc)):
            self.assertIs(risk542(inputs,replace(p,settlement=q))[0].state,RangeState385.BLOCKED)

    def test_unverified_release(self):
        inputs,p=fixture545()
        for session in (replace(p.settlement.release_session,verified=False),
                        replace(p.settlement.release_session,calendar_version="wrong"),
                        replace(p.settlement.release_session,session_type=SessionType.AUCTION)):
            q=replace(p.settlement,release_session=session)
            self.assertIs(risk542(inputs,replace(p,settlement=q))[0].state,RangeState385.BLOCKED)

    def test_prior_failure_and_invalid_plan(self):
        inputs,p=fixture545()
        prior=replace(p.prior,band=replace(p.prior.band,session_period_id="wrong"))
        self.assertIs(risk542(inputs,replace(p,prior=prior))[0].state,RangeState385.BLOCKED)
        for bad in (replace(p,prior=None),replace(p,settlement=None)):
            _,s=evaluate(inputs,bad)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

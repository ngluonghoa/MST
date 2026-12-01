"""§558 fictional strategy-scoped settlement, never a fill."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b5_settlement558 import B5SettlementPlan558
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.session_calendar import TradingSession, SessionType
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_session557 import fixture557
from test_b5_support552 import rf552
from swing_trading.engine import evaluate_baseline_preview
from test_baseline_engine375 import request, row


def fixture558(strategy=Strategy.SHORT, *, failed=False):
    inputs,p=fixture557(strategy,failed=failed)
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
    return inputs,B5SettlementPlan558(p,s)


class B5Settlement558Tests(unittest.TestCase):
    def test_both_strategies(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture558(strategy,failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertTrue(r.private_settlement.candidate_match)
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_required_exit_before_release(self):
        inputs,p=fixture558()
        q=replace(p.settlement,required_exit_from_utc=p.settlement.hypothetical_entry_utc+timedelta(hours=1))
        self.assertIs(rf552(inputs,replace(p,settlement=q))[0].state,RangeState385.NONMATCH)

    def test_wrong_scope_and_policy_clock(self):
        inputs,p=fixture558()
        for q in (replace(p.settlement,instrument_id="wrong"),replace(p.settlement,strategy=Strategy.SWING),
                  replace(p.settlement,known_at_utc=p.settlement.hypothetical_entry_utc)):
            self.assertIs(rf552(inputs,replace(p,settlement=q))[0].state,RangeState385.BLOCKED)

    def test_unverified_release(self):
        inputs,p=fixture558()
        for session in (replace(p.settlement.release_session,verified=False),
                        replace(p.settlement.release_session,calendar_version="wrong"),
                        replace(p.settlement.release_session,session_type=SessionType.AUCTION)):
            q=replace(p.settlement,release_session=session)
            self.assertIs(rf552(inputs,replace(p,settlement=q))[0].state,RangeState385.BLOCKED)

    def test_prior_failure_and_invalid_plan(self):
        inputs,p=fixture558()
        prior=replace(p.prior,band=replace(p.prior.band,session_period_id="wrong"))
        self.assertIs(rf552(inputs,replace(p,prior=prior))[0].state,RangeState385.BLOCKED)
        for bad in (replace(p,prior=None),replace(p,settlement=None)):
            result=evaluate_baseline_preview(inputs,requests=(request("B5",bad,strategy=Strategy.SHORT,variant="B5/E_RECLAIM"),))
            self.assertIsNone(row(result,"B5",Strategy.SHORT).private_preview)
            s=next(x for x in result.safe_phase_summary()["zones"]
                   if x["zone_id"]=="B5" and x["strategy"]==Strategy.SHORT.value)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

"""§575 fictional B7 settlement policy; no fill or authority."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b7_settlement575 import B7SettlementPlan575, inspect_b7_settlement575_preview
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.session_calendar import TradingSession, SessionType
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_session574 import fixture574
from test_b7_bound570 import rf570
from test_b7_support_preview409 import run


def fixture575(*, choch=False, tf=Timeframe.M15, strategy=Strategy.SHORT):
    data, p, variant = fixture574(choch=choch, tf=tf, strategy=strategy)
    target = data.snapshots_for(tf)[p.target_index].selected
    k = target.market_bar_key
    entry = target.verified_at_utc + timedelta(days=1)
    release = entry + timedelta(days=4)
    def session(t, name):
        return TradingSession(k.exchange, t.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date(),
            name, SessionType.CONTINUOUS, t, t+timedelta(hours=1), k.calendar_version,
            "fictional-rule", "fictional-source", True)
    terms = B8SettlementPlan427(k.instrument_id, strategy, "fictional-policy",
        target.verified_at_utc, session(entry, "entry"), session(release, "release"),
        entry, release, release)
    return data, B7SettlementPlan575(p, terms), variant


class B7Settlement575Tests(unittest.TestCase):
    def test_both_variants_and_strategies(self):
        for choch in (False, True):
            for strategy in Strategy:
                data,p,variant=fixture575(choch=choch,strategy=strategy)
                r,s=rf570(data,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertTrue(r.private_settlement.candidate_match)
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_required_exit_before_release(self):
        data,p,v=fixture575()
        q=replace(p.settlement,required_exit_from_utc=p.settlement.hypothetical_entry_utc+timedelta(hours=1))
        self.assertIs(rf570(data,replace(p,settlement=q),v)[0].state,RangeState385.NONMATCH)

    def test_wrong_scope_and_policy_clock(self):
        data,p,v=fixture575()
        for q in (replace(p.settlement,instrument_id="wrong"),replace(p.settlement,strategy=Strategy.SWING),
                  replace(p.settlement,known_at_utc=p.settlement.hypothetical_entry_utc)):
            self.assertIs(rf570(data,replace(p,settlement=q),v)[0].state,RangeState385.BLOCKED)

    def test_unverified_release(self):
        data,p,v=fixture575()
        for session in (replace(p.settlement.release_session,verified=False),
                        replace(p.settlement.release_session,calendar_version="wrong"),
                        replace(p.settlement.release_session,session_type=SessionType.AUCTION)):
            q=replace(p.settlement,release_session=session)
            self.assertIs(rf570(data,replace(p,settlement=q),v)[0].state,RangeState385.BLOCKED)

    def test_prior_failure_and_invalid_plan(self):
        data,p,v=fixture575()
        prior=replace(p.prior,band=replace(p.prior.band,session_period_id="wrong"))
        self.assertIs(rf570(data,replace(p,prior=prior),v)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,settlement=None)):
            with self.assertRaises(ValueError):
                inspect_b7_settlement575_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=q)
            row,safe=run(data,q,strategy=Strategy.SHORT,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in safe["phases"]))

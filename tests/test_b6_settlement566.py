"""§566 fictional B6 settlement policy; no fill or authority."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b6_settlement566 import B6SettlementPlan566, inspect_b6_settlement566_preview
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.session_calendar import TradingSession, SessionType
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_session565 import fixture565
from test_b6_volume562 import rf562
from test_b6_baseline_preview387 import evaluate


def fixture566(*, compression=False, strategy=Strategy.SHORT):
    data, p, variant = fixture565(compression=compression, strategy=strategy)
    target = data.snapshots_for(Timeframe.D1)[p.target_index].selected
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
    return data, B6SettlementPlan566(p, terms), variant


class B6Settlement566Tests(unittest.TestCase):
    def test_both_variants_and_strategies(self):
        for compression in (False, True):
            for strategy in Strategy:
                data,p,variant=fixture566(compression=compression,strategy=strategy)
                r,s=rf562(data,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertTrue(r.private_settlement.candidate_match)
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_required_exit_before_release(self):
        data,p,v=fixture566()
        q=replace(p.settlement,required_exit_from_utc=p.settlement.hypothetical_entry_utc+timedelta(hours=1))
        self.assertIs(rf562(data,replace(p,settlement=q),v)[0].state,RangeState385.NONMATCH)

    def test_wrong_scope_and_policy_clock(self):
        data,p,v=fixture566()
        for q in (replace(p.settlement,instrument_id="wrong"),replace(p.settlement,strategy=Strategy.SWING),
                  replace(p.settlement,known_at_utc=p.settlement.hypothetical_entry_utc)):
            self.assertIs(rf562(data,replace(p,settlement=q),v)[0].state,RangeState385.BLOCKED)

    def test_unverified_release(self):
        data,p,v=fixture566()
        for session in (replace(p.settlement.release_session,verified=False),
                        replace(p.settlement.release_session,calendar_version="wrong"),
                        replace(p.settlement.release_session,session_type=SessionType.AUCTION)):
            q=replace(p.settlement,release_session=session)
            self.assertIs(rf562(data,replace(p,settlement=q),v)[0].state,RangeState385.BLOCKED)

    def test_prior_failure_and_invalid_plan(self):
        data,p,v=fixture566()
        prior=replace(p.prior,band=replace(p.prior.band,session_period_id="wrong"))
        self.assertIs(rf562(data,replace(p,prior=prior),v)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,settlement=None)):
            with self.assertRaises(ValueError):
                inspect_b6_settlement566_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=q)
            row,safe=evaluate(data,strategy=Strategy.SHORT,cfg=q,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in safe["phases"]))

"""§534 fictional session witnesses, no inferred settlement or fill."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import unittest

from swing_trading.b3_settlement534 import B3SettlementPlan534
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.session_calendar import TradingSession,SessionType
from swing_trading.range_baseline_preview385 import RangeState385
from test_b3_range527 import run527 as run
from test_b3_session533 import model533


def model534(tf=Timeframe.H1,strategy=Strategy.SHORT,variant="B3/E_BOS_UP"):
    inputs,p = model533(frame=tf,strategy=strategy,variant=variant)
    row = inputs.snapshots_for(tf)[p.target_index].selected
    k = row.market_bar_key
    entry = row.verified_at_utc+timedelta(days=1)
    release = entry+timedelta(days=4)
    def session(t,name):
        return TradingSession(k.exchange,t.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date(),
            name,SessionType.CONTINUOUS,t,t+timedelta(hours=1),k.calendar_version,
            "fictional-rule","fictional-source",True)
    s = B8SettlementPlan427(k.instrument_id,strategy,"fictional-policy",row.verified_at_utc,
        session(entry,"entry"),session(release,"release"),entry,release,release)
    return inputs,B3SettlementPlan534(p,s)


class B3Settlement534Tests(unittest.TestCase):
    def test_both_frames_and_strategies(self):
        for tf in (Timeframe.H1,Timeframe.D1):
            for strategy in Strategy:
                inputs,p = model534(tf,strategy)
                row,_ = run(inputs,p,strategy=strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state,RangeState385.MATCH)
                self.assertTrue(r.private_settlement.candidate_match)
                self.assertFalse(row.private_preview.action_eligible)

    def test_required_exit_before_release(self):
        inputs,p = model534()
        s = replace(p.settlement,required_exit_from_utc=p.settlement.hypothetical_entry_utc+timedelta(hours=1))
        self.assertIs(run(inputs,replace(p,settlement=s))[0].private_preview.assessments[-1][1].state,RangeState385.NONMATCH)

    def test_wrong_scope_and_policy_clock(self):
        inputs,p = model534()
        for s in (replace(p.settlement,instrument_id="wrong"),replace(p.settlement,strategy=Strategy.SWING),
                  replace(p.settlement,known_at_utc=p.settlement.hypothetical_entry_utc)):
            self.assertIs(run(inputs,replace(p,settlement=s))[0].private_preview.assessments[-1][1].state,RangeState385.BLOCKED)

    def test_unverified_or_wrong_release_session(self):
        inputs,p = model534()
        for session in (replace(p.settlement.release_session,verified=False),
                        replace(p.settlement.release_session,calendar_version="wrong"),
                        replace(p.settlement.release_session,session_type=SessionType.AUCTION)):
            s = replace(p.settlement,release_session=session)
            self.assertIs(run(inputs,replace(p,settlement=s))[0].private_preview.assessments[-1][1].state,RangeState385.BLOCKED)

    def test_prior_failure(self):
        inputs,p = model534()
        prior = replace(p.prior,band=replace(p.prior.band,session_period_id="wrong"))
        self.assertIs(run(inputs,replace(p,prior=prior))[0].private_preview.assessments[-1][1].state,RangeState385.BLOCKED)

    def test_invalid_explicit_plan(self):
        inputs,p = model534()
        for bad in (replace(p,prior=None),replace(p,settlement=replace(p.settlement,policy_version="")),
                    replace(p,settlement=None)):
            self.assertIsNone(run(inputs,bad)[0].private_preview)

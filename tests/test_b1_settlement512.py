"""§512 fictional settlement after causal B1 session."""
from dataclasses import replace
from datetime import timedelta
from zoneinfo import ZoneInfo
import json
import unittest

from swing_trading.b1_settlement512 import B1SettlementPlan512
from swing_trading.b8_settlement427 import B8SettlementPlan427
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.session_calendar import TradingSession,SessionType
from swing_trading.s1_context_preview439 import S1State439
from swing_trading.unified_mode459 import EngineMode
from test_b1_session511 import fixture
from test_b1_market506 import proof
from test_b1_major508 import MAJOR
from test_b1_decline499 import run


def bind(inputs,p,strategy=Strategy.SHORT):
    row=inputs.snapshots_for(Timeframe.D1)[p.target_index].selected
    k=row.market_bar_key
    entry=row.verified_at_utc+timedelta(days=1)
    release=entry+timedelta(days=4)
    def session(t,name):
        return TradingSession(k.exchange,t.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date(),
            name,SessionType.CONTINUOUS,t,t+timedelta(hours=1),k.calendar_version,
            "fictional-rule","fictional-source",True)
    s=B8SettlementPlan427(k.instrument_id,strategy,"fictional-policy",row.verified_at_utc,
        session(entry,"entry"),session(release,"release"),entry,release,release)
    return B1SettlementPlan512(p,s)


class B1Settlement512Tests(unittest.TestCase):
    def test_variants_strategies_modes(self):
        for early in ("B1/E_RECLAIM","B1/E_BOS_UP"):
            for major in (False,True):
                for strategy in Strategy:
                    for mode in (EngineMode.RESEARCH,EngineMode.VALIDATION):
                        inputs,p=fixture(early,major)
                        a,s=proof(inputs,bind(inputs,p,strategy),MAJOR if major else early,strategy,mode)
                        self.assertIs(a[-1][1].state,S1State439.MATCH)
                        self.assertFalse(s["publication_allowed"])
                        self.assertNotIn("private_settlement",json.dumps(s))

    def test_exit_before_release(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        s=q.settlement
        q=replace(q,settlement=replace(s,required_exit_from_utc=s.hypothetical_entry_utc+timedelta(hours=1)))
        self.assertIs(proof(inputs,q)[0][-1][1].state,S1State439.NONMATCH)

    def test_wrong_scope_and_late_policy(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        for kw in (dict(instrument_id="wrong"),dict(strategy=Strategy.SWING),
                   dict(known_at_utc=q.settlement.hypothetical_entry_utc)):
            self.assertIs(proof(inputs,replace(q,settlement=replace(q.settlement,**kw)))[0][-1][1].state,S1State439.BLOCKED)

    def test_invalid_session_witness(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        for kw in (dict(verified=False),dict(calendar_version="wrong"),dict(session_type=SessionType.AUCTION)):
            s=replace(q.settlement,release_session=replace(q.settlement.release_session,**kw))
            self.assertIs(proof(inputs,replace(q,settlement=s))[0][-1][1].state,S1State439.BLOCKED)

    def test_prior_nonmatch_preserved(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        q=replace(q,prior=replace(p,band=replace(p.band,session_period_id="wrong")))
        self.assertIs(proof(inputs,q)[0][-1][1].state,S1State439.BLOCKED)

    def test_invalid_explicit_policy(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        r,_=run(inputs,replace(q,settlement=replace(q.settlement,policy_version="")))
        self.assertIsNone(r.private_preview)

    def test_wrong_prior_type(self):
        inputs,p=fixture()
        q=bind(inputs,p)
        r,_=run(inputs,replace(q,prior=p.prior))
        self.assertIsNone(r.private_preview)

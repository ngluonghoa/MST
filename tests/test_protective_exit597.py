"""§597 protective exit independent of sell detector match; hypothetical only."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.position_risk596 import inspect_protective_exit597
from test_position_evidence596 import fixture596


def fixture597():
    d,p=fixture596()
    b=d.snapshots_for(Timeframe.M15)[-1].selected
    d=replace(d,as_of_utc=b.verified_at_utc+timedelta(seconds=1))
    known=b.market_bar_key.bar_start_utc-timedelta(seconds=1)
    p=replace(p,known_at_utc=known,stop_known_at_utc=known,protective_stop=b.close)
    return d,p


def run597(d,p):
    return inspect_protective_exit597(d,strategy=Strategy.SHORT,snapshots=(p,),
                                     max_age_seconds=86400,timeframe=Timeframe.M15)


class ProtectiveExit597Tests(unittest.TestCase):
    def test_stop_breach_at_boundary_and_no_order(self):
        d,p=fixture597()
        q=run597(d,p)
        self.assertEqual(q.state,"PROTECTIVE_EXIT_CANDIDATE",q.reason)
        self.assertFalse(q.action_eligible)
        self.assertIsNone(q.sell_quantity)
        self.assertEqual(run597(d,replace(p,protective_stop=p.protective_stop-D(".01"))).state,"NONMATCH")

    def test_position_settlement_and_policy_clock(self):
        d,p=fixture597()
        self.assertEqual(run597(d,replace(p,settled_shares=0)).reason,"STOP_BREACH_WITHOUT_SETTLED_SHARES")
        self.assertEqual(run597(d,replace(p,shares=0,settled_shares=0)).state,"BLOCKED")
        self.assertEqual(run597(d,replace(p,stop_known_at_utc=d.as_of_utc)).reason,"POSITION_OR_STOP_KNOWN_AFTER_BAR_START")
        self.assertEqual(run597(d,replace(p,protective_stop=None,stop_known_at_utc=None)).state,"MISSING_INPUT")

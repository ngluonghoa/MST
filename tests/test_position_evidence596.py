"""§596 explicit no-input/flat/open/stale/conflicting position scenarios."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.contracts import Strategy
from swing_trading.position_risk596 import PositionSnapshot596,PositionState596,resolve_position596
from test_b8_base415 import fixture


def fixture596():
    d,_=fixture()
    p=PositionSnapshot596(d.instrument_id,d.exchange,Strategy.SHORT,"fixture-account","r1",
        d.as_of_utc-timedelta(seconds=60),100,50,D(9),d.as_of_utc-timedelta(days=1))
    return d,p


class PositionEvidence596Tests(unittest.TestCase):
    def test_missing_not_flat_and_hypothetical_only(self):
        d,p=fixture596()
        def run(*snapshots):
            return resolve_position596(d,strategy=Strategy.SHORT,snapshots=snapshots,max_age_seconds=60)
        self.assertIs(run().state,PositionState596.NOT_PROVIDED)
        self.assertIs(run(replace(p,shares=0,settled_shares=0)).state,PositionState596.FLAT_CANDIDATE)
        q=run(p)
        self.assertIs(q.state,PositionState596.OPEN_CANDIDATE)
        self.assertFalse(q.position_verified)
        self.assertIsNone(q.sell_quantity)
        self.assertEqual(run(p,p),q)

    def test_stale_future_conflict_and_invalid_counts(self):
        d,p=fixture596()
        def run(*snapshots):
            return resolve_position596(d,strategy=Strategy.SHORT,snapshots=snapshots,max_age_seconds=60)
        self.assertIs(run(replace(p,known_at_utc=p.known_at_utc-timedelta(seconds=1))).state,PositionState596.STALE)
        self.assertIs(run(replace(p,known_at_utc=d.as_of_utc+timedelta(seconds=1))).state,PositionState596.UNVERIFIED)
        self.assertIs(run(p,replace(p,revision="r2")).state,PositionState596.CONFLICTING)
        self.assertIs(run(replace(p,strategy=Strategy.SWING)).state,PositionState596.CONFLICTING)
        for q in (replace(p,settled_shares=101),replace(p,shares=True),replace(p,protective_stop=D(0))):
            with self.assertRaises(ValueError):
                run(q)

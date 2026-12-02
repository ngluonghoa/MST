from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_timeline719 import SnapshotMarks726, equity_at726
from swing_trading.synthetic_portfolio_actions689 import Mark695
from test_synthetic_timeline725 import timeline725


def marks726():
    states = timeline725().states()
    l = states[2].lots[0]
    f = l.proof.fill
    return Mark695(f.instrument_id,f.venue,"raw",Fraction(f.price),f.event_utc,f.known_utc)


class MarkEquity726Tests(unittest.TestCase):
    def test_initial_acquired_and_sold_equity(self):
        a = timeline725().states()
        e = SnapshotMarks726(0,(),0)
        self.assertEqual(equity_at726(a[0],e).equity,a[0].config.initial_cash)
        m = marks726()
        p = equity_at726(a[2],SnapshotMarks726(2,(m,),0))
        self.assertEqual(p.equity,a[2].cash+m.price*a[2].lots[0].proof.fill.shares)
        self.assertEqual(equity_at726(a[4],e).equity,equity_at726(a[5],e).equity)
        for changes in ({"ordinal":-1},{"ordinal":True},{"marks":[m]},{"marks":(None,)},{"max_age_seconds":-1}):
            with self.assertRaises(ValueError):
                replace(e,**changes)
        for state,ev in ((a[2],e),(a[0],SnapshotMarks726(0,(m,),0)),(None,e),(a[0],None)):
            with self.assertRaises(ValueError):
                equity_at726(state,ev)

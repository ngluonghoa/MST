from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import drawdown_report698, DividendState694, settle_dividend694
from test_synthetic_portfolio_actions697 import point697
from test_synthetic_portfolio_actions694 import receipt694
from test_synthetic_portfolio_actions693 import state693


class Drawdown698Tests(unittest.TestCase):
    def test_exact_observed_peak_drawdown_and_no_authority(self):
        a = point697()
        t = a.cutoff+timedelta(seconds=1)
        m = replace(a.marks[0],price=Fraction(4),event_utc=t,known_utc=t)
        b = replace(a,marks=(m,),cutoff=t)
        r = drawdown_report698((a,b))
        self.assertEqual(r.max_drawdown,(a.equity-b.equity)/a.equity)
        self.assertEqual((r.initial_equity,r.final_equity,r.peak_equity),(a.equity,b.equity,a.equity))
        self.assertEqual(r,drawdown_report698((a,b)))
        self.assertEqual(drawdown_report698((a,)).max_drawdown,0)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.validated_backtest)
        for points in ((),[a],(None,),(a,a),(b,a)):
            with self.assertRaises(ValueError):
                drawdown_report698(points)
        before = replace(a,state=DividendState694(state693()))
        with self.assertRaises(ValueError):
            drawdown_report698((a,replace(before,cutoff=t)))
        with self.assertRaises(ValueError):
            drawdown_report698((before,b))
        settled = replace(a,state=settle_dividend694(a.state,receipt694()),cutoff=receipt694().known_utc)
        self.assertEqual(drawdown_report698((a,settled)).max_drawdown,0)
        with self.assertRaises(ValueError):
            drawdown_report698((replace(a,cutoff=settled.cutoff),replace(settled,cutoff=settled.cutoff+timedelta(seconds=1),max_age_seconds=86401)))

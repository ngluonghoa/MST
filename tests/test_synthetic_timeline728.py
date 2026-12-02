from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_timeline719 import timeline_report728
from test_synthetic_timeline727 import curve727


class TimelineReport728Tests(unittest.TestCase):
    def test_initial_to_settlement_drawdown_reproducible(self):
        curve = curve727()
        values = tuple(p.equity for p in curve.points())
        r = timeline_report728(curve)
        self.assertEqual(r.points,6)
        self.assertEqual(r.initial_equity,values[0])
        self.assertEqual(r.final_equity,values[-1])
        self.assertEqual(r.peak_equity,max(values))
        self.assertEqual(r.max_drawdown,max((max(values[:i+1])-v)/max(values[:i+1])
                                            for i,v in enumerate(values)))
        self.assertEqual(r,timeline_report728(curve))
        self.assertFalse(r.validated_backtest)
        self.assertEqual(r.decision,"NO_TRADE")
        obs = list(curve.observations)
        obs[2] = replace(obs[2],marks=(replace(obs[2].marks[0],price=Fraction(1)),))
        changed = timeline_report728(replace(curve,observations=tuple(obs)))
        self.assertGreater(changed.max_drawdown,r.max_drawdown)
        self.assertNotEqual(changed.digest,r.digest)
        with self.assertRaises(ValueError):
            timeline_report728(None)

from dataclasses import replace
import unittest
from swing_trading.synthetic_timeline719 import TimelineCurve727, SnapshotMarks726
from test_synthetic_timeline725 import timeline725
from test_synthetic_timeline726 import marks726


def curve727():
    t = timeline725()
    m = marks726()
    return TimelineCurve727(t,tuple(SnapshotMarks726(i,(m,) if i in (2,3) else (),0)
                                    for i in range(len(t.events)+1)))


class Curve727Tests(unittest.TestCase):
    def test_every_transition_has_exact_ordered_mark_evidence(self):
        a = curve727()
        points = a.points()
        self.assertEqual(len(points),6)
        self.assertEqual(points[0].equity,a.timeline.config.initial_cash)
        self.assertEqual(points[0].equity,points[1].equity)
        self.assertEqual(points[4].equity,points[5].equity)
        for observations in (a.observations[:-1],a.observations[::-1],(None,)*6,
                             tuple(replace(o,marks=()) for o in a.observations)):
            with self.assertRaises(ValueError):
                replace(a,observations=observations)
        with self.assertRaises(ValueError):
            replace(a,timeline=None)

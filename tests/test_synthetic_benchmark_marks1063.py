import unittest
from fractions import Fraction as F
from datetime import timedelta
from test_synthetic_execution659 import T
from swing_trading.synthetic_constrained_mark949 import Equity953
from swing_trading.synthetic_benchmark_marks1059 import _points1063


def equity1063(at,value):
    return Equity953(at,F(value),F(0),F(0),F(0),F(0))


def points1063_fixture():
    a = (equity1063(T,100),equity1063(T,80),equity1063(T+timedelta(seconds=1),120))
    b = (equity1063(T,100),equity1063(T,110),equity1063(T+timedelta(seconds=1),110))
    return _points1063(a,b,0)


class PairedPoints1063Tests(unittest.TestCase):
    def test_same_time_pre_event_and_post_event_rows_are_distinct(self):
        p = points1063_fixture()
        self.assertEqual(len(p),3)
        self.assertEqual((p[0].ordinal,p[1].ordinal),(0,1))
        self.assertEqual(p[0].primary.at,p[1].primary.at)
        with self.assertRaises(ValueError):
            _points1063(tuple(x.primary for x in p),tuple(x.reference for x in p[1:]),0)

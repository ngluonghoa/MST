from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_universe829 import Outcome836,Slice836
from test_synthetic_universe831 import universe831
from test_synthetic_universe834 import witness834
from test_synthetic_universe835 import regime835
from test_synthetic_temporal809 import day


def slice836():
    u = universe831()
    o = Outcome836("sample",u.instruments[0],day(1),day(2),Fraction(1))
    return Slice836(u,day(1),(witness834(),),regime835(),(o,),day(3))


class Slice836Tests(unittest.TestCase):
    def test_exact_point_in_time_sample_and_no_missing_zero(self):
        s = slice836()
        o = s.outcomes[0]
        self.assertEqual(replace(s,outcomes=()).outcomes,())
        for changes in ({"witnesses":()},{"outcomes":(o,o)},
                        {"outcomes":(replace(o,instrument=s.universe.instruments[1]),)},
                        {"outcomes":(replace(o,known_at=day(4)),)},
                        {"regime":regime835(cutoff=2)},{"report_as_of":day(0)}):
            with self.assertRaises(ValueError):
                replace(s,**changes)
        with self.assertRaises(ValueError):
            replace(o,known_at=day(1))

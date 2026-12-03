from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import Score821
from test_synthetic_temporal809 import day
from test_synthetic_selection819 import candidate819


def score821(c=None,key="val",n=1,known=6):
    c = c or candidate819()
    return Score821(c.digest,key,Fraction(n),day(known))


class Score821Tests(unittest.TestCase):
    def test_exact_synthetic_observation(self):
        s = score821()
        self.assertEqual(s.net_r,1)
        for changes in ({"candidate_digest":"bad"},{"sample_id":""},
                        {"net_r":1.0},{"synthetic_only":False},
                        {"known_at":day(6).replace(tzinfo=None)}):
            with self.assertRaises(ValueError):
                replace(s,**changes)

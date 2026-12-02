from dataclasses import replace
import unittest
from swing_trading.synthetic_timeline719 import Buy720
from test_synthetic_portfolio676 import reserved676, partial676
from test_synthetic_portfolio669 import proof669


def buy720():
    r = reserved676().reservations[0].risk
    return Buy720(proof669(r.order,r.terms))


class Buy720Tests(unittest.TestCase):
    def test_replay_exact_acquisition(self):
        a = buy720()
        self.assertEqual(a.apply(reserved676()),partial676())
        for bad in (None,object()):
            with self.assertRaises(ValueError):
                Buy720(bad)
        with self.assertRaises(ValueError):
            a.apply(None)
        with self.assertRaises(ValueError):
            a.apply(partial676())

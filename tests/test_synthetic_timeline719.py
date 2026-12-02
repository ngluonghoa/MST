from dataclasses import replace
import unittest
from swing_trading.synthetic_timeline719 import Reserve719
from swing_trading.synthetic_portfolio669 import initial_portfolio674
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671
from test_synthetic_portfolio676 import reserved676


class Reserve719Tests(unittest.TestCase):
    def test_replay_exact_reservation(self):
        e = Reserve719(risk670())
        s = initial_portfolio674(config671())
        self.assertEqual(e.apply(s),reserved676())
        with self.assertRaises(ValueError):
            Reserve719(None)
        with self.assertRaises(ValueError):
            e.apply(None)
        with self.assertRaises(ValueError):
            e.apply(e.apply(s))

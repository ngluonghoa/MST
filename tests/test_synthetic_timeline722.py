from datetime import timedelta
import unittest
from swing_trading.synthetic_timeline719 import Freeze722
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio676 import partial676


class Freeze722Tests(unittest.TestCase):
    def test_explicit_phase_freeze(self):
        s = partial676()
        self.assertEqual(Freeze722(s.as_of).apply(s),initial_liquidation685(s))
        t = s.as_of+timedelta(seconds=1)
        self.assertEqual(Freeze722(t).apply(s).base.as_of,t)
        for state in (None,initial_liquidation685(s)):
            with self.assertRaises(ValueError):
                Freeze722(s.as_of).apply(state)
        with self.assertRaises(ValueError):
            Freeze722(s.as_of-timedelta(seconds=1)).apply(s)

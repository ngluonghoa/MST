import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from test_synthetic_constrained_roundtrip964 import buy_samples964
from swing_trading.synthetic_constrained_roundtrip959 import boundary965, buy_curve964


class Boundary965Tests(unittest.TestCase):
    def test_exact_phase_transition_and_mark_identity(self):
        e = cash930()
        b = buy_samples964(e.replay.plan.buys)
        s = samples954(e)
        result = boundary965(e, b, s, 0)
        opening = buy_curve964(e.replay.plan.buys, b, 0)[-1]
        self.assertEqual(result.equity, opening.equity)
        self.assertEqual(result.receivable, 0)
        self.assertEqual(result.realized_pnl, 0)
        for change in ({"price": Fraction(11)}, {"revision": "other-revision"}):
            altered = replace(s[0], marks=(replace(s[0].marks[0], **change),))
            with self.assertRaises(ValueError):
                boundary965(e, b, (altered,) + s[1:], 0)

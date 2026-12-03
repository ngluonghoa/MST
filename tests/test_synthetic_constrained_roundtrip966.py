import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from test_synthetic_constrained_roundtrip964 import buy_samples964
from swing_trading.synthetic_constrained_roundtrip959 import roundtrip_curve966


class Roundtrip966Tests(unittest.TestCase):
    def test_complete_path_and_cross_phase_revision_integrity(self):
        e = cash930()
        b = buy_samples964(e.replay.plan.buys)
        s = samples954(e)
        rows = roundtrip_curve966(e, b, s, 0)
        self.assertEqual(tuple(r.at for r in rows), (b[0].at,) + tuple(x.at for x in b[:-1] + s))
        self.assertEqual(rows[0].equity, e.replay.plan.buys.budget.config.initial_cash)
        self.assertEqual(rows[1].at, rows[0].at)
        self.assertGreater(rows[1].marked_value, 0)
        self.assertEqual(sum(r.at == s[0].at for r in rows), 1)
        first = next(x for x in b[:-1] if x.marks)
        old = first.marks[0]
        boundary = s[0].marks[0]
        bad = replace(boundary, revision=old.revision, price=Fraction(11))
        left = b[:-1] + (replace(b[-1], marks=(bad,)),)
        right = (replace(s[0], marks=(bad,)),) + s[1:]
        with self.assertRaises(ValueError):
            roundtrip_curve966(e, left, right, 0)

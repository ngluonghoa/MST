import unittest
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark951 import marks_at951
from swing_trading.synthetic_constrained_mark949 import cutoffs949, values952


class Valuation952Tests(unittest.TestCase):
    def test_currency_units_and_closed_holdings(self):
        e = cash930()
        at = cutoffs949(e)[0]
        p = Fraction(23, 2)
        rows = values952(e, at, marks_at951(e, at, p), 0)
        units = Fraction(e.replay.plan.buys.budget.config.unit_multiplier)
        self.assertEqual(sum(r.value for r in rows), 600 * units * p)
        self.assertEqual(values952(e, e.cutoff, (), 0), ())

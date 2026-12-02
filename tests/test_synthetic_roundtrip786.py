from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_roundtrip779 import phase_equity786
from test_synthetic_roundtrip781 import marks781


class Phase786Tests(unittest.TestCase):
    def test_freeze_no_artificial_gain_and_phase_changes_reconcile(self):
        e = marks781()
        r = phase_equity786(e)
        self.assertEqual(r.buy_change+r.liquidation_change,r.liquidation_final-r.initial)
        i = len(e.trip.buy.states)+1
        o = e.observations[i]
        bad = replace(o,marks=tuple(replace(m,price=m.price+Fraction(1)) for m in o.marks))
        with self.assertRaises(ValueError):
            phase_equity786(replace(e,observations=e.observations[:i]+(bad,)+e.observations[i+1:]))

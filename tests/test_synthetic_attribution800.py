from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import instrument_marks800,lot_marks799
from test_synthetic_roundtrip781 import marks781


class InstrumentMarks800Tests(unittest.TestCase):
    def test_grouped_value_cost_and_unrealized_change(self):
        e = marks781()
        for lots,rows in zip(lot_marks799(e),instrument_marks800(e)):
            self.assertEqual(len(rows),len({(r.instrument_id,r.venue) for r in lots}))
            for r in rows:
                group = [x for x in lots if (x.instrument_id,x.venue)==(r.instrument_id,r.venue)]
                self.assertEqual(r.shares,sum(x.shares for x in group))
                self.assertEqual(r.cost_basis,sum((x.cost_basis for x in group),Fraction(0)))
                self.assertEqual(r.value,sum((x.value for x in group),Fraction(0)))
                self.assertEqual(r.unrealized_change,r.value-r.cost_basis)

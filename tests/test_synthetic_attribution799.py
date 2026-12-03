import unittest
from fractions import Fraction
from swing_trading.synthetic_attribution799 import lot_marks799
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_roundtrip781 import marks781


class LotMarks799Tests(unittest.TestCase):
    def test_per_lot_notional_reconciles_each_observed_transition(self):
        e = marks781()
        lots = lot_marks799(e)
        self.assertEqual(len(lots),len(e.observations))
        self.assertTrue(any(lots))
        self.assertEqual(lots[0],())
        self.assertEqual(lots[-1],())
        for held,row in zip(lots,equity_rows783(e)):
            self.assertEqual(sum((x.value for x in held),Fraction(0)),row.marked_holdings)
            self.assertTrue(all(x.value==x.units*x.price for x in held))
            self.assertEqual(len({x.lot_id for x in held}),len(held))
        with self.assertRaises(ValueError):
            lot_marks799(None)

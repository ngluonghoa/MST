import unittest
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_mark989 import inventory990


class MultiMarkInventory990Tests(unittest.TestCase):
    def test_residual_scope_and_basis(self):
        p = multi_cash979()
        rows = inventory990(p,p.buys.plan.cutoff)
        self.assertEqual(tuple(x.instrument_id for x in rows),("SYNTH","ZZZ"))
        self.assertEqual(sum(x.shares for x in rows),1200)
        self.assertEqual(sum((x.cost for x in rows),Fraction(0)),Fraction(57117,5))
        self.assertEqual(inventory990(p,p.cutoff),())

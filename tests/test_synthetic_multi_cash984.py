import unittest
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import residual984


class MultiResidual984Tests(unittest.TestCase):
    def test_per_book_lots_and_shared_cost_conservation(self):
        p = multi_cash979()
        before = residual984(p,p.buys.plan.cutoff)
        self.assertEqual(tuple(r.instrument for r in before),("SYNTH","ZZZ"))
        self.assertEqual(sum(x.remaining for r in before for x in r.lots),1200)
        self.assertEqual(sum((x.residual_cost for r in before for x in r.lots),Fraction(0)),Fraction(57117,5))
        self.assertEqual(sum(x.remaining for r in residual984(p,p.cutoff) for x in r.lots),0)

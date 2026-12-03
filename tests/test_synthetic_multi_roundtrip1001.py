import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_multi_roundtrip999 import holdings1001,cutoffs999,balance1000


class MultiBuyHoldings1001Tests(unittest.TestCase):
    def test_exact_causal_inventory_and_basis(self):
        t = trace976(multi969())
        for at in cutoffs999(t):
            h = holdings1001(t,at)
            b = balance1000(t,at)
            self.assertEqual(sum(x.shares for x in h),b.acquired)
            self.assertEqual(sum(x.cost for x in h),b.acquisition_cost)
        self.assertEqual(tuple(x.instrument_id for x in holdings1001(t,t.plan.cutoff)),("SYNTH","ZZZ"))
        self.assertEqual(sum(x.cost for x in holdings1001(t,t.plan.cutoff)),Fraction(57117,5))

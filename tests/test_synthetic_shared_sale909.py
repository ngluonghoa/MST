import unittest
from fractions import Fraction
from swing_trading.synthetic_shared_sale909 import lots909
from swing_trading.synthetic_shared_budget899 import trace906
from test_synthetic_shared_budget899 import budget899


def buys909():
    return trace906(budget899())


class Lots909Tests(unittest.TestCase):
    def test_shared_observation_has_distinct_order_lot_identity(self):
        lots = lots909(buys909())
        self.assertEqual(sum(x.acquisition.shares for x in lots),600)
        self.assertEqual(sum((x.cost for x in lots),Fraction(0)),Fraction(57117,10))
        self.assertEqual(len({x.key for x in lots}),len(lots))

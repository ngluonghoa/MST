from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import replay925,orders926
from swing_trading.synthetic_execution659 import Lifecycle666
from test_synthetic_settled919 import plan919


class Orders926Tests(unittest.TestCase):
    def test_unreleased_orders_not_fabricated_filled(self):
        p = plan919()
        a = orders926(replay925(p))
        self.assertTrue(all(r.state.state is Lifecycle666.FILLED for r in a))
        b = orders926(replay925(replace(p,releases=())))
        self.assertTrue(all(r.state.filled==0 and r.state.remaining==300 for r in b))

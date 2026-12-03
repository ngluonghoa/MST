from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import Contender879
from test_synthetic_execution660 import order660


def contender879(index=0):
    order = replace(order660(), order_id=f"order-{index}", alert_id=f"alert-{index}")
    return Contender879(order,index)


class Contender879Tests(unittest.TestCase):
    def test_exact_declared_fixture_priority(self):
        a,b = contender879(),contender879(1)
        self.assertLess(a.key,b.key)
        for changes in ({"tie_priority":True},{"tie_priority":-1},{"tie_priority":4096},{"order":None}):
            with self.assertRaises(ValueError):
                replace(a,**changes)

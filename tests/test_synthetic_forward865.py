from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import Inventory865, State861, Decision862
from test_synthetic_forward863 import pair863
from test_synthetic_forward864 import delivery864
from test_synthetic_temporal809 import day


def inventory865():
    a = pair863()
    b = pair863(1, State861.MISSING, Decision862.NOT_EVALUATED, Decision862.NOT_EVALUATED)
    return Inventory865(a.schedule, (a, b), (delivery864(a),), day(20))


class Inventory865Tests(unittest.TestCase):
    def test_complete_closed_scope_and_delivery(self):
        i = inventory865()
        for changes in ({"pairs": i.pairs[:1]}, {"pairs": tuple(reversed(i.pairs))},
                        {"as_of": day(19)}, {"deliveries": (replace(i.deliveries[0], delivered_at=day(21)),)},
                        {"deliveries": (replace(i.deliveries[0], schedule_digest="0"*64),)}):
            with self.assertRaises(ValueError):
                replace(i, **changes)
        self.assertEqual(len(i.pairs), 2)

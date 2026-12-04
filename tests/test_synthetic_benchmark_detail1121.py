import unittest
from dataclasses import replace
from functools import lru_cache
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_detail1119 import orders1121


@lru_cache(maxsize=1)
def order_fixture1121():
    return orders1121(input1099().study)


class Order1121Tests(unittest.TestCase):
    def test_real_terminal_state_and_inventory(self):
        rows = order_fixture1121()
        self.assertTrue(rows)
        self.assertEqual(len(rows),len({(r.arm,r.order.order_id) for r in rows}))
        with self.assertRaisesRegex(ValueError,"EXACT_LIFECYCLE"):
            replace(rows[0],state=replace(rows[0].state,remaining=rows[0].state.remaining+1))

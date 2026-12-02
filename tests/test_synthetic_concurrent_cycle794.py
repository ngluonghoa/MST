import unittest
from swing_trading.synthetic_concurrent_cycle789 import identity794,disjoint794
from test_synthetic_concurrent_cycle793 import cycles793


class Identity794Tests(unittest.TestCase):
    def test_global_inventory_not_only_realized_fills(self):
        a,b = cycles793()
        ids = identity794(a)
        self.assertEqual(len(ids.orders),4)
        self.assertEqual(len(ids.alerts),4)
        self.assertEqual(len(ids.observations),8)
        disjoint794((a,b))
        with self.assertRaises(ValueError):
            disjoint794((a,a))
        with self.assertRaises(ValueError):
            identity794(None)

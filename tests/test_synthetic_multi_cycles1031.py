import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cycles1029 import Closed1029,identity1031,disjoint1031


class MultiIdentity1031Tests(unittest.TestCase):
    def test_all_buy_sell_ids_tracked_and_cycle_reuse_rejected(self):
        a = Closed1029(multi_cash979())
        ids = identity1031(a)
        self.assertEqual(len(ids.orders),8)
        self.assertEqual(len(ids.alerts),8)
        self.assertEqual(len(ids.observations),16)
        disjoint1031((a,))
        with self.assertRaisesRegex(ValueError,"MST_1031_GLOBAL_ID_REUSE"):
            disjoint1031((a,a))

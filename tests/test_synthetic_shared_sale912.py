from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sale909 import validate_ids912
from swing_trading.synthetic_shared_sessions889 import replay895
from test_synthetic_shared_sale911 import sale911


class Ids912Tests(unittest.TestCase):
    def test_cross_phase_identity_disjoint(self):
        s = sale911()
        validate_ids912(s)
        ss = s.sells.study
        a,b = ss.orders.contenders
        a = replace(a,order=replace(a.order,alert_id=s.buys.budget.risks[0].order.alert_id))
        altered = replay895(replace(ss,orders=replace(ss.orders,contenders=(a,b))))
        with self.assertRaises(ValueError):
            validate_ids912(replace(s,sells=altered))

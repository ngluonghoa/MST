from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import Queue881
from test_synthetic_shared879 import contender879
from test_synthetic_shared880 import pool880


def queue881():
    return Queue881(pool880(),(contender879(),contender879(1)))


class Queue881Tests(unittest.TestCase):
    def test_exact_priority_and_scope(self):
        q = queue881()
        a,b = q.contenders
        for contenders in ((b,a),(a,a),(a,replace(b,tie_priority=a.tie_priority)),
                           (a,replace(b,order=replace(b.order,alert_id=a.order.alert_id))),
                           (a,replace(b,order=replace(b.order,instrument_id="OTHER"))),
                           (a,replace(b,order=replace(b.order,shares=101)))):
            with self.assertRaises(ValueError):
                replace(q,contenders=contenders)

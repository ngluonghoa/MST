from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sessions889 import Orders891
from test_synthetic_shared_sessions889 import calendar889
from test_synthetic_shared879 import contender879
from test_synthetic_execution659 import T


def orders891():
    a,b = contender879(),contender879(1)
    return Orders891(calendar889(),tuple(replace(c,order=replace(c.order,shares=300,
                      expires_utc=T+timedelta(days=2))) for c in (a,b)))


class Orders891Tests(unittest.TestCase):
    def test_global_queue(self):
        o = orders891()
        a,b = o.contenders
        for rows in ((b,a),(a,a),(a,replace(b,order=replace(b.order,shares=101))),
                     (a,replace(b,order=replace(b.order,instrument_id="OTHER")))):
            with self.assertRaises(ValueError):
                replace(o,contenders=rows)

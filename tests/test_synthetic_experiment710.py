from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_experiment709 import OrderHistory710
from swing_trading.synthetic_execution659 import Lifecycle666, Terminal666
from test_synthetic_experiment709 import submissions709


def histories710():
    s = submissions709()
    b = s.scope.state.base.lots[0].proof.fill
    q = s.scope.state.sales[0].proof.fill
    return (OrderHistory710(s.orders[0],(b,),None,s.scope.cutoff),
            OrderHistory710(s.orders[1],(q,),None,s.scope.cutoff))


class History710Tests(unittest.TestCase):
    def test_lifecycle_partial_cancel_and_wrong_scope(self):
        h = histories710()[0]
        self.assertEqual(h.result.state,Lifecycle666.PARTIAL)
        t = h.cutoff+timedelta(seconds=1)
        c = Terminal666(h.order.order_id,Lifecycle666.CANCELLED,t,t,"fixture")
        self.assertEqual(replace(h,terminal=c,cutoff=t).result.state,Lifecycle666.CANCELLED)
        for changes in ({"order":None},{"fills":h.fills*2},{"fills":(None,)},
                        {"terminal":object()},{"cutoff":h.cutoff-timedelta(seconds=1)},
                        {"terminal":c}):
            with self.assertRaises(ValueError):
                replace(h,**changes)

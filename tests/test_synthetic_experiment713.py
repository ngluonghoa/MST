from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_experiment709 import ReconciledBook713, OrderHistory710
from swing_trading.synthetic_execution659 import Terminal666, Lifecycle666
from test_synthetic_experiment711 import book711
from test_synthetic_experiment712 import extra_sell712
from test_synthetic_portfolio_metrics706 import unfilled706
from swing_trading.synthetic_experiment709 import SubmissionInventory709, OrderBook711


class Exposure713Tests(unittest.TestCase):
    def test_active_reservation_and_expired_unfilled_buy(self):
        ReconciledBook713(book711())
        ReconciledBook713(extra_sell712())
        i = unfilled706()
        s = SubmissionInventory709(i.scope,"submitted",i.orders,True)
        h = OrderHistory710(i.orders[0],(),None,i.scope.cutoff)
        ReconciledBook713(OrderBook711(s,(h,)))
        b = book711()
        o = replace(b.submissions.orders[0],order_id="extra",alert_id="extra")
        h = OrderHistory710(o,(),None,b.submissions.scope.cutoff)
        new = replace(b,submissions=replace(b.submissions,orders=b.submissions.orders+(o,)),
                      histories=b.histories+(h,))
        with self.assertRaises(ValueError):
            ReconciledBook713(new)
        t = b.submissions.scope.cutoff
        rejected = replace(h,terminal=Terminal666(o.order_id,Lifecycle666.REJECTED,t,t,"fixture"))
        ReconciledBook713(replace(new,histories=b.histories+(rejected,)))

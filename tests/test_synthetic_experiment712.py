from dataclasses import replace
import unittest
from swing_trading.synthetic_experiment709 import reconcile_portfolio712, OrderHistory710
from test_synthetic_experiment711 import book711


def extra_sell712():
    b = book711()
    o = replace(b.submissions.orders[1],order_id="unfilled-sell",alert_id="unfilled-alert")
    return replace(b,submissions=replace(b.submissions,orders=b.submissions.orders+(o,)),
                   histories=b.histories+(OrderHistory710(o,(),None,b.submissions.scope.cutoff),))


class Reconcile712Tests(unittest.TestCase):
    def test_exact_fills_and_extra_zero_fill_sell(self):
        b = book711()
        reconcile_portfolio712(b)
        reconcile_portfolio712(extra_sell712())
        a,c = b.histories
        for h in (replace(c,fills=()),replace(c,fills=(replace(c.fills[0],shares=1),))):
            with self.assertRaises(ValueError):
                reconcile_portfolio712(replace(b,histories=(a,h)))
        with self.assertRaises(ValueError):
            reconcile_portfolio712(None)

from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_experiment709 import SubmissionInventory709
from test_synthetic_portfolio_metrics706 import inventory706


def submissions709():
    i = inventory706()
    return SubmissionInventory709(i.scope,"submission-r1",i.orders,True)


class Submissions709Tests(unittest.TestCase):
    def test_complete_fixture_inventory_unique_and_causal(self):
        s = submissions709()
        self.assertEqual(len(s.orders),2)
        for changes in ({"scope":None},{"revision":""},{"complete_fixture_inventory":False},
                        {"orders":s.orders*2},{"orders":[s.orders[0]]},{"orders":(None,)},
                        {"orders":(s.orders[0],replace(s.orders[1],alert_id=s.orders[0].alert_id))},
                        {"orders":(replace(s.orders[0],submitted_utc=s.scope.cutoff+timedelta(seconds=1)),)}):
            with self.assertRaises(ValueError):
                replace(s,**changes)

from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_concurrent759 import ConcurrentPlan760
from test_synthetic_concurrent759 import buy759
from test_synthetic_portfolio671 import config671


def plan760():
    a,b = buy759(),buy759(True)
    return ConcurrentPlan760(config671(),a.result.schedule.cutoff,(a,b))


class Plan760Tests(unittest.TestCase):
    def test_shared_config_and_cutoff(self):
        p = plan760()
        self.assertEqual(len(p.buys),2)
        for changes in ({"config":None},{"buys":[p.buys[0]]},{"buys":(None,)},
                        {"cutoff":p.cutoff+timedelta(seconds=1)},
                        {"config":replace(p.config,currency_policy="other")}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
        self.assertEqual(replace(p,buys=()).buys,())

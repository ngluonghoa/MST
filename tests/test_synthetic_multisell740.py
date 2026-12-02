from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import ReleaseInventory740
from test_synthetic_multisell739 import sell_schedule739
from test_synthetic_portfolio_sales679 import release679
from test_synthetic_execution659 import T


def inventory740():
    return ReleaseInventory740(sell_schedule739(),(release679(),))


class Release740Tests(unittest.TestCase):
    def test_exact_frozen_lot_and_pre_submission_known_release(self):
        a = inventory740()
        self.assertEqual(len(a.releases),1)
        for changes in ({"schedule":None},{"releases":()},{"releases":a.releases*2},
                        {"releases":(None,)},{"releases":(replace(a.releases[0],known_utc=T+timedelta(seconds=1)),)}):
            with self.assertRaises(ValueError):
                replace(a,**changes)

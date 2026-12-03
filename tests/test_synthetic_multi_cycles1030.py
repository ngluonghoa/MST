import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cycles1029 import Closed1029,funding1030,next_config1030


class MultiFunding1030Tests(unittest.TestCase):
    def test_exact_cash_only_no_backdating_or_cross_account(self):
        a = Closed1029(multi_cash979())
        c = next_config1030(a,a.plan.cutoff+timedelta(days=1),
                            risk_limit=Fraction(2000),max_instruments=2)
        funding1030(a,c)
        self.assertEqual(c.initial_cash,a.settled_cash)
        for changes in ({"initial_cash":c.initial_cash+1},{"account_id":"different"},
                        {"frozen_utc":a.plan.cutoff-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                funding1030(a,replace(c,**changes))

from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import initial_portfolio674, reserve_order675
from test_synthetic_execution659 import T
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671


class Reserve675Tests(unittest.TestCase):
    def test_independent_orders_compete_for_same_explicit_capital(self):
        a = risk670()
        b = risk670(order_id="b", alert_id="b", instrument_id="other")
        s = initial_portfolio674(config671())
        one = reserve_order675(s,a)
        two = reserve_order675(one,b)
        self.assertEqual((one.cash_reserved,two.cash_reserved,two.available_cash), (2004,4008,992))
        self.assertEqual(s.cash_reserved,0)
        for second in (a, risk670(order_id="c"), risk670(alert_id="c")):
            with self.assertRaises(ValueError):
                reserve_order675(one,second)
        for config in (replace(s.config, initial_cash=Fraction(3000)),
                       replace(s.config, risk_limit=Fraction(300)), replace(s.config,max_instruments=1)):
            first = reserve_order675(initial_portfolio674(config),a)
            with self.assertRaises(ValueError):
                reserve_order675(first,b)
        with self.assertRaises(ValueError):
            reserve_order675(replace(s, as_of=T+timedelta(seconds=1)),a)

from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared879 import Terminals882
from swing_trading.synthetic_execution659 import Terminal666, Lifecycle666
from test_synthetic_shared881 import queue881
from test_synthetic_execution659 import T


def terminals882():
    return Terminals882(queue881(),())


class Terminals882Tests(unittest.TestCase):
    def test_exact_terminal_and_no_retroactive_application(self):
        e = terminals882()
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        self.assertEqual(replace(e,terminals=(t,)).terminal_for("order-0"),t)
        for terms in ((t,t),(replace(t,order_id="missing"),),
                      (replace(t,known_utc=T+timedelta(seconds=1)),)):
            with self.assertRaises(ValueError):
                replace(e,terminals=terms)

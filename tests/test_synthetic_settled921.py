from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import eligibility921
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_settled919 import plan919


class Eligibility921Tests(unittest.TestCase):
    def test_terminal_precedes_quote_and_no_future_submission(self):
        p = plan919()
        o = p.sells.orders.contenders[0].order
        t = Terminal666(o.order_id,Lifecycle666.CANCELLED,o.submitted_utc,o.submitted_utc,"fixture")
        changed = replace(p,sells=replace(p.sells,terminals=(t,)))
        self.assertTrue(all(o.order_id not in ids for _,ids in eligibility921(changed)))
        self.assertTrue(all(o.order_id in ids for _,ids in eligibility921(p)))

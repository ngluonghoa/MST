from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import event_key772,ordered_sell_events772
from swing_trading.synthetic_portfolio_sales679 import SaleRecord682,CashReceipt684
from test_synthetic_concurrent_sell771 import receipts771


class Events772Tests(unittest.TestCase):
    def test_global_order_is_causal_and_deterministic(self):
        _,e = receipts771()
        events = ordered_sell_events772(e)
        self.assertEqual(len(events),8)
        self.assertEqual(tuple(type(x) for x in events),(SaleRecord682,)*4+(CashReceipt684,)*4)
        self.assertEqual(events,ordered_sell_events772(replace(e,plan=replace(e.plan,results=e.plan.results[::-1]),receipts=e.receipts[::-1])))
        self.assertEqual(tuple(event_key772(x) for x in events),tuple(sorted(event_key772(x) for x in events)))
        with self.assertRaises(ValueError):
            event_key772(None)
        with self.assertRaises(ValueError):
            ordered_sell_events772(None)

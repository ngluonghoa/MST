from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import ordered_events763,event_key763
from swing_trading.synthetic_timeline719 import Reserve719,Buy720
from test_synthetic_concurrent760 import plan760


class Order763Tests(unittest.TestCase):
    def test_same_clock_reservations_precede_fills_and_input_order_irrelevant(self):
        p = plan760()
        events = ordered_events763(p)
        self.assertEqual(events,ordered_events763(replace(p,buys=p.buys[::-1])))
        self.assertEqual(tuple(type(e) for e in events[:4]),(Reserve719,Reserve719,Buy720,Buy720))
        self.assertEqual(tuple(event_key763(e) for e in events),tuple(sorted(event_key763(e) for e in events)))
        with self.assertRaises(ValueError):
            event_key763(None)

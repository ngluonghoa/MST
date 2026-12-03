from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import replay885,reconcile886
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared882 import terminals882
from test_synthetic_execution659 import T
from datetime import timedelta


class Reconciliation886Tests(unittest.TestCase):
    def test_terminal_precedence_and_order_reconciliation(self):
        e = terminals882()
        rows = reconcile886(replay885(e))
        self.assertEqual(tuple(r.state.state for r in rows),(Lifecycle666.FILLED,Lifecycle666.FILLED))
        self.assertEqual(tuple(r.fill_count for r in rows),(1,2))
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        rows = reconcile886(replay885(replace(e,terminals=(t,))))
        self.assertEqual((rows[0].state.state,rows[0].state.filled),(Lifecycle666.CANCELLED,0))
        self.assertEqual(rows[1].state.filled,200)
        late = replace(t,event_utc=T+timedelta(seconds=1),known_utc=T+timedelta(seconds=1))
        with self.assertRaises(ValueError):
            reconcile886(replay885(replace(e,terminals=(late,))))

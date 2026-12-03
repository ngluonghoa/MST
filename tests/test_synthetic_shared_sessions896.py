from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sessions889 import replay895,lifecycle896
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared_sessions892 import study892
from test_synthetic_execution659 import T


class Lifecycle896Tests(unittest.TestCase):
    def test_cancel_between_sessions_preserves_partial(self):
        s = study892()
        at = T+timedelta(hours=5)
        t = Terminal666("order-1",Lifecycle666.CANCELLED,at,at,"fixture")
        rows = lifecycle896(replay895(replace(s,terminals=(t,))))
        self.assertEqual(rows[0].state.state,Lifecycle666.FILLED)
        self.assertEqual((rows[1].state.state,rows[1].state.filled,rows[1].state.remaining),
                         (Lifecycle666.CANCELLED,100,200))

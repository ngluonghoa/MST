import unittest
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_multi_cycles1029 import Closed1029


class ClosedMulti1029Tests(unittest.TestCase):
    def test_only_fully_settled_flat_evidence_can_reuse_capital(self):
        p = multi_cash979()
        c = Closed1029(p)
        self.assertGreater(c.settled_cash,0)
        with self.assertRaisesRegex(ValueError,"MST_1029_FLAT_SETTLED_ONLY"):
            Closed1029(multi_cash979(receive=False))
        a,b = p.books
        unsold = replace(b,replay=replay925(replace(b.replay.plan,releases=())),receipts=())
        with self.assertRaisesRegex(ValueError,"MST_1029_FLAT_SETTLED_ONLY"):
            Closed1029(replace(p,books=(a,unsold)))

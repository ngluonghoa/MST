import unittest
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import closed_lots940
from swing_trading.synthetic_multi_metrics1009 import closed1011


class MultiClosed1011Tests(unittest.TestCase):
    def test_closed_only_without_cross_book_contamination(self):
        p = multi_cash979()
        self.assertEqual(closed1011(p),tuple(l for b in p.books for l in closed_lots940(b.replay)))
        a,b = p.books
        unsold = replace(b,replay=replay925(replace(b.replay.plan,releases=())),receipts=())
        self.assertEqual(closed1011(replace(p,books=(a,unsold))),closed_lots940(a.replay))

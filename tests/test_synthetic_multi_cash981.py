import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_constrained_cash929 import events931
from swing_trading.synthetic_multi_cash979 import events981


class MultiSaleEvents981Tests(unittest.TestCase):
    def test_exact_books_and_causal_event_order(self):
        p = multi_cash979()
        rows = events981(p)
        self.assertEqual(rows, tuple(sorted(rows,key=lambda r:(r.event.at,r.event.kind,r.book,r.ordinal))))
        for i,b in enumerate(p.books):
            self.assertEqual(tuple(r.event for r in rows if r.book==i), events931(b))

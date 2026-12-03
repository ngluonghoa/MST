import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_constrained_metrics939 import allocations939
from swing_trading.synthetic_multi_metrics1009 import outcomes1009


class MultiOutcomes1009Tests(unittest.TestCase):
    def test_exact_book_allocation_identity(self):
        p = multi_cash979()
        rows = outcomes1009(p)
        self.assertEqual(tuple(r.instrument for r in rows),("SYNTH","ZZZ"))
        for r,book in zip(rows,p.books):
            self.assertEqual(r.allocations,allocations939(book.replay))
        self.assertEqual(len({lot.key for r in rows for lot in r.lots}),sum(len(r.lots) for r in rows))

import unittest
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_shared_budget899 import events901, Kind901
from swing_trading.synthetic_multi_budget969 import events971


class MultiEvents971Tests(unittest.TestCase):
    def test_exact_local_sequences_and_reserve_before_fill(self):
        p = multi969()
        rows = events971(p)
        for i, b in enumerate(p.books):
            self.assertEqual(tuple(r.event for r in rows if r.book == i), events901(b))
        first = tuple(r.event.kind for r in rows if r.event.at == rows[0].event.at)
        rank = {Kind901.RESERVE: 0, Kind901.RELEASE: 1, Kind901.FILL: 2}
        self.assertEqual(tuple(map(rank.__getitem__, first)), tuple(sorted(map(rank.__getitem__, first))))
        self.assertEqual(rows, events971(p))

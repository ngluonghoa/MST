import unittest
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_multi_roundtrip999 import cutoffs999


class MultiBuyCutoffs999Tests(unittest.TestCase):
    def test_exact_shared_state_and_session_cutoffs(self):
        t = trace976(multi969())
        p = t.plan
        times = cutoffs999(t)
        self.assertEqual(times, tuple(sorted({p.config.frozen_utc,p.cutoff,
            *(s.at for s in t.states),*(s.cutoff for b in p.books
                for s in b.replay.study.orders.calendar.pools)})))

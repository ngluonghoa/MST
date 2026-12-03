from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import replay925
from test_synthetic_settled919 import plan919


class Replay925Tests(unittest.TestCase):
    def test_constrained_trace_and_global_capacity(self):
        p = plan919()
        a = replay925(p)
        self.assertEqual(sum(q.filled for q in a.quotes),600)
        b = replay925(replace(p,releases=p.releases[:1]))
        self.assertLess(sum(q.filled for q in b.quotes),600)
        self.assertEqual(sum(q.filled for q in replay925(replace(p,releases=())).quotes),0)
        with self.assertRaises(ValueError):
            replace(a,quotes=a.quotes[:-1])

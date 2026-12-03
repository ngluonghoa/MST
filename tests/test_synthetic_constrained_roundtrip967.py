import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from test_synthetic_constrained_roundtrip964 import buy_samples964
from swing_trading.synthetic_constrained_roundtrip959 import (
    roundtrip_curve966, roundtrip_metrics967)


class RoundtripMetrics967Tests(unittest.TestCase):
    def test_full_path_drawdown_and_return_from_initial_capital(self):
        e = cash930()
        b = list(buy_samples964(e.replay.plan.buys))
        i = next(i for i, sample in enumerate(b[:-1]) if sample.marks)
        b[i] = replace(b[i], marks=tuple(replace(m, price=Fraction(1)) for m in b[i].marks))
        b = tuple(b)
        s = samples954(e)
        rows = roundtrip_curve966(e, b, s, 0)
        m = roundtrip_metrics967(e, b, s, 0)
        trace = e.replay.plan.buys
        budget = trace.budget
        self.assertLess(rows[1].equity, rows[0].equity)
        high = rows[0].equity
        maximum = Fraction(0)
        for row in rows:
            high = max(high, row.equity)
            maximum = max(maximum, (high - row.equity) / high)
        self.assertEqual(m.drawdown.maximum, maximum)
        self.assertGreater(m.drawdown.maximum, 0)
        self.assertEqual(m.performance.window_return, (rows[-1].equity - rows[0].equity) / rows[0].equity)
        self.assertEqual(m.peak_acquisition_reserved, max(p.reserved(budget.risks) for p in trace.states))
        self.assertEqual(m.peak_acquisition_risk, max(p.risk(budget.risks) for p in trace.states))
        self.assertEqual(m.minimum_available_cash, min(*(p.cash(budget.config) - p.reserved(budget.risks)
                                                         for p in trace.states), *(r.cash for r in rows)))

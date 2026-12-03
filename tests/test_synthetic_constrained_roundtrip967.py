import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from test_synthetic_constrained_roundtrip964 import buy_samples964
from swing_trading.synthetic_constrained_roundtrip959 import (
    buy_curve964, roundtrip_curve966, roundtrip_metrics967)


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
        buy = buy_curve964(e.replay.plan.buys, b, 0)
        high = rows[0].equity
        maximum = Fraction(0)
        for row in rows:
            high = max(high, row.equity)
            maximum = max(maximum, (high - row.equity) / high)
        self.assertEqual(m.drawdown.maximum, maximum)
        self.assertGreater(m.drawdown.maximum, 0)
        self.assertEqual(m.performance.window_return, (rows[-1].equity - rows[0].equity) / rows[0].equity)
        self.assertEqual(m.peak_acquisition_reserved, max(p.balance.reserved for p in buy))
        self.assertEqual(m.peak_acquisition_risk, max(p.balance.risk for p in buy))
        self.assertEqual(m.minimum_available_cash, min(*(p.balance.available for p in buy),
                                                       *(r.cash for r in rows)))

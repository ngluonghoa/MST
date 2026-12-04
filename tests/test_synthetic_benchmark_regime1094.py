import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import holding1094
from swing_trading.synthetic_multi_regime1019 import Regime1019


class RegimeHolding1094Tests(unittest.TestCase):
    def test_supported_and_empty(self):
        r = reports_fixture1090()
        rows = {x.regime:x for x in holding1094(r)}
        self.assertEqual(rows[Regime1019.BULL].weighted_mean_seconds_delta,F(0))
        self.assertGreater(rows[Regime1019.BULL].primary.realized_shares,0)
        self.assertIsNone(rows[Regime1019.UNKNOWN].weighted_mean_seconds_delta)
        with self.assertRaises(ValueError):
            holding1094(replace(r,reference=replace(r.reference,holding=r.reference.holding[:-1])))

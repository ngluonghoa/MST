import unittest
from dataclasses import replace
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import holding1105


class HoldingReconcile1105Tests(unittest.TestCase):
    def test_weighted_mean_and_full_moment_reconciliation(self):
        v = views_fixture1100()
        h = v.execution.holding
        self.assertEqual(holding1105(v),(h.primary.weighted_mean_seconds,h.reference.weighted_mean_seconds))
        with self.assertRaisesRegex(ValueError,"EXACT_WEIGHTED_HOLDING"):
            holding1105(replace(v,regimes=replace(v.regimes,holding=())))

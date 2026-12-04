import unittest
from dataclasses import replace
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import shares1104


class ShareReconcile1104Tests(unittest.TestCase):
    def test_exact_sell_buy_and_holding_shares(self):
        v = views_fixture1100()
        e = v.execution
        self.assertEqual(shares1104(v),(e.execution.primary.sell.executed_shares,e.execution.reference.sell.executed_shares))
        with self.assertRaisesRegex(ValueError,"EXACT_SHARE_INVENTORY"):
            shares1104(replace(v,regimes=replace(v.regimes,support=())))
        h = replace(e.holding.primary,remaining_shares=1)
        with self.assertRaisesRegex(ValueError,"EXACT_SETTLED_HOLDING"):
            shares1104(replace(v,execution=replace(e,holding=replace(e.holding,primary=h))))

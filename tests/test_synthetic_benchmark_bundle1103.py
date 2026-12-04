import unittest
from dataclasses import replace
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import outcomes1103


class LotReconcile1103Tests(unittest.TestCase):
    def test_regime_and_execution_counts_and_pnl(self):
        v = views_fixture1100()
        self.assertEqual(outcomes1103(v),(v.execution.outcomes.primary.count,v.execution.outcomes.reference.count))
        with self.assertRaisesRegex(ValueError,"EXACT_REGIME_LOT_COUNTS"):
            outcomes1103(replace(v,regimes=replace(v.regimes,support=())))
        q = v.execution.quality
        for field,pattern in (("closed_count","EXACT_QUALITY_COUNTS"),("gross_positive_net_pnl","EXACT_REALIZED_PNL")):
            bad = replace(q.primary,**{field:getattr(q.primary,field)+1})
            with self.assertRaisesRegex(ValueError,pattern):
                outcomes1103(replace(v,execution=replace(v.execution,quality=replace(q,primary=bad))))

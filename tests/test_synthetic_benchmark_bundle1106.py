import unittest
from dataclasses import replace
from fractions import Fraction as F
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import regime1106


class RegimeReconcile1106Tests(unittest.TestCase):
    def test_regime_pnl_and_cycle_cash_cannot_drift(self):
        v = views_fixture1100()
        self.assertEqual(regime1106(v),F(0))
        p = v.regimes.pnl
        c = v.regimes.contributions
        for attr,rows,field,pattern in (
                ("pnl",p,"primary_pnl","EXACT_REGIME_PNL"),
                ("contributions",c,"primary_pnl","EXACT_CYCLE_REGIME_CASH"),
                ("pnl",p,"return_delta","EXACT_REGIME_RETURN")):
            bad = replace(rows[0],**{field:getattr(rows[0],field)+1})
            with self.assertRaisesRegex(ValueError,pattern):
                regime1106(replace(v,regimes=replace(v.regimes,**{attr:(bad,)+rows[1:]})))

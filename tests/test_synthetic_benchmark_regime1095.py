import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import contributions1095
from swing_trading.synthetic_multi_regime1019 import Regime1019


class RegimeContribution1095Tests(unittest.TestCase):
    def test_exact_keys_and_conservation(self):
        r = reports_fixture1090()
        rows = contributions1095(r,F(100),2)
        self.assertEqual(len(rows),2*len(Regime1019))
        self.assertEqual(sum(x.return_delta for x in rows),F(0))
        with self.assertRaises(ValueError):
            contributions1095(r,F(100),1)
        c = r.reference.contributions
        changed = replace(c[0],realized_pnl=c[0].realized_pnl+1)
        with self.assertRaises(ValueError):
            contributions1095(replace(r,reference=replace(r.reference,contributions=(changed,)+c[1:])),F(100),2)

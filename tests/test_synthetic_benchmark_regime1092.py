import unittest
from dataclasses import replace
from fractions import Fraction as F
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import pnl1092


class RegimePnL1092Tests(unittest.TestCase):
    def test_nonzero_signed_regime_contribution_and_original_capital(self):
        r = reports_fixture1090()
        a = r.primary.outcomes
        changed = replace(r,primary=replace(r.primary,outcomes=(replace(a[0],realized_pnl=a[0].realized_pnl-3),)+a[1:]))
        rows = pnl1092(changed,F(100))
        self.assertEqual(rows[0].return_delta,F(-3,100))
        self.assertEqual(sum(x.return_delta for x in rows),F(-3,100))
        with self.assertRaisesRegex(ValueError,"COMMON_POSITIVE_CAPITAL"):
            pnl1092(r,F(0))
        with self.assertRaisesRegex(ValueError,"EXACT_OUTCOME_LABELS"):
            pnl1092(replace(r,reference=replace(r.reference,outcomes=())),F(100))

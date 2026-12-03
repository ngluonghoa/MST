import unittest
from dataclasses import replace
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import support1091
from swing_trading.synthetic_multi_regime1019 import Regime1019


class RegimeSupport1091Tests(unittest.TestCase):
    def test_zero_and_unknown_retained_with_exact_support(self):
        r = reports_fixture1090()
        rows = {x.regime:x for x in support1091(r)}
        self.assertEqual(set(rows),set(Regime1019))
        self.assertTrue(rows[Regime1019.BULL].both_supported)
        self.assertFalse(rows[Regime1019.UNKNOWN].both_supported)
        self.assertFalse(rows[Regime1019.RANGE].both_supported)
        self.assertTrue(all(x.closed_lot_delta==0 for x in rows.values()))
        with self.assertRaisesRegex(ValueError,"EXACT_REGIME_SUPPORT"):
            support1091(replace(r,reference=replace(r.reference,support=r.reference.support[:-1])))

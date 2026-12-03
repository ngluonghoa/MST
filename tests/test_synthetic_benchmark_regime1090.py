import unittest
from functools import lru_cache
from test_synthetic_benchmark_regime1089 import paired1089
from swing_trading.synthetic_benchmark_regime1089 import reports1090
from swing_trading.synthetic_multi_regime1019 import Regime1019


@lru_cache(maxsize=1)
def reports_fixture1090():
    return reports1090(paired1089())


class PairedReports1090Tests(unittest.TestCase):
    def test_exact_common_regime_inventory(self):
        r = reports_fixture1090()
        self.assertEqual(r.primary,r.reference)
        self.assertEqual(tuple(x.regime for x in r.primary.outcomes),tuple(Regime1019))
        self.assertEqual(r.primary.evidence,r.reference.evidence)
        with self.assertRaisesRegex(ValueError,"EXACT_PAIR"):
            reports1090(None)

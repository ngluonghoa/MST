from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import attribution_report808,equity_attribution804
from swing_trading.synthetic_roundtrip779 import marked_round_trip788
from test_synthetic_roundtrip781 import marks781


class Report808Tests(unittest.TestCase):
    def test_exact_report_identity_threshold_and_non_authority(self):
        e = marks781()
        limit = Fraction(1,10)
        r = attribution_report808(e,limit)
        self.assertEqual(r,attribution_report808(e,limit))
        self.assertEqual(r.roundtrip_digest,marked_round_trip788(e).digest)
        self.assertEqual(r.changes,equity_attribution804(e))
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.validated_backtest)
        self.assertNotEqual(r.digest,attribution_report808(e,Fraction(1,5)).digest)
        self.assertEqual(r.scope,"SYNTHETIC_OBSERVED_MARK_ATTRIBUTION_ONLY")

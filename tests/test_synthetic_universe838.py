from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import universe_report838
from test_synthetic_universe836 import slice836
from test_synthetic_universe835 import regime835


class UniverseReport838Tests(unittest.TestCase):
    def test_deterministic_visible_scope_and_no_source_authority(self):
        s = slice836()
        r = universe_report838((s,))
        self.assertEqual((r.requested,r.eligible,r.observed),(3,1,1))
        self.assertEqual(r,universe_report838((replace(s,universe=replace(s.universe,
                         instruments=tuple(reversed(s.universe.instruments))),),)))
        self.assertNotEqual(r.evidence_digest,universe_report838((replace(s,outcomes=()),)).evidence_digest)
        self.assertNotEqual(r.evidence_digest,universe_report838((replace(s,
                            regime=replace(regime835(),snapshot_id="other")),)).evidence_digest)
        self.assertFalse(r.source_coverage_verified)
        self.assertEqual(r.decision,"NO_TRADE")

"""§631 report cross-zone replay coverage without claiming no-signal or qualification; fixture-only."""
import json
import unittest
from test_cross_zone_replay630 import fixture630, run630

class CrossZoneSummary631Tests(unittest.TestCase):
    def test_private_summary_counts_unrequested_separately(self):
        d,p,rows,keys=fixture630()
        r=run630(d,p,rows,keys)
        s=r.safe_summary()
        self.assertEqual(s["frames"],2)
        self.assertGreater(s["unrequested_variants"],0)
        self.assertEqual(s["complete_candidates"],sum(e.complete for f in r.private_frames for e in f.private_preview.private_evidence))
        self.assertFalse(s["oos_qualified"])
        self.assertEqual(s["decision"],"NO_TRADE")
        self.assertNotIn(d.instrument_id,json.dumps(s))
        self.assertNotIn(p.profile.configuration_sha256,json.dumps(s))

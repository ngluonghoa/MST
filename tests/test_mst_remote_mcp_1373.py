import unittest

from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1250 import NOW


class RuntimeReviewExactIdentityTests(unittest.TestCase):
    def test_equal_subclass_inventory_digest_is_terminal_drift(self):
        class Text(str):
            pass

        g, r = reviewed()
        object.__setattr__(r, "inventory_sha256", Text(r.inventory_sha256))
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_read(r, {"symbol": "FIXTURE"}, NOW)
        self.assertEqual(g.status()["phase"], "HELD")

    def test_exact_review_still_prepares_read(self):
        g, r = reviewed()
        self.assertEqual(g.begin_read(r, {"symbol": "FIXTURE"}, NOW).provider, "VCBS")

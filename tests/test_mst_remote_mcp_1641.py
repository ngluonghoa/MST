import unittest
from scripts.mst_remote_mcp_observed1244 import ObservedRegistrationGuard, ObservedDenied, canonical_bytes, decode_metadata
from test_mst_remote_mcp_1246 import qualified
from test_mst_remote_mcp_1247 import REDIRECT


class ObservedRegistrationDisposalTests(unittest.TestCase):
    def test_terminal_disposes_owned_qualification(self):
        for abandon in (False, True):
            guard = ObservedRegistrationGuard(qualified(), REDIRECT)
            intent = guard.begin()
            if abandon:
                guard.abandon_ambiguous(intent)
            else:
                response = dict(decode_metadata(intent.body), client_id="fictional-client")
                self.assertEqual(guard.complete(intent, 201, "application/json", canonical_bytes(response)).client.client_id, "fictional-client")
            self.assertIsNone(guard._guard)
            self.assertIsNone(guard._q)
            self.assertIsNone(guard._qualification_pin)
            with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REGISTRATION_HOLD"):
                guard.begin()

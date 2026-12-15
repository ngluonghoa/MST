import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationGuard, RegistrationDenied
from test_mst_remote_mcp_1208 import binding, body


class RegistrationDisposalTests(unittest.TestCase):
    def test_completion_failure_and_abandon_dispose_intent(self):
        for mode in ("success", "failure", "abandon"):
            guard = RegistrationGuard(binding())
            intent = guard.begin()
            if mode == "success":
                self.assertEqual(guard.complete(intent, 201, "application/json", body()).client_id, "fictional-client")
            elif mode == "failure":
                with self.assertRaises(RegistrationDenied):
                    guard.complete(intent, 503, "application/json", b'{}')
            else:
                guard.abandon_ambiguous(intent)
            self.assertIsNone(guard._intent)
            self.assertIsNone(guard._pin)

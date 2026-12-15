import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, registered_client_id


class DirectRegistrationIdentityWireTests(unittest.TestCase):
    def test_extension_values_are_bounded_before_identity_extraction(self):
        self.assertEqual(registered_client_id({"client_id": "synthetic"}), "synthetic")
        for value in ({"x": object()}, "é" * 12000):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_RESPONSE_INVALID"):
                registered_client_id({"client_id": "synthetic", "vendor": value})

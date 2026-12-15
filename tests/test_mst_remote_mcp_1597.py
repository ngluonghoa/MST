import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, registered_client_id


class RegistrationIdentityCardinalityTests(unittest.TestCase):
    def test_oversized_direct_object_denied(self):
        self.assertEqual(registered_client_id({"client_id": "fictional-client"}), "fictional-client")
        obj = {str(n): None for n in range(65537)}
        obj["client_id"] = "fictional-client"
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_RESPONSE_INVALID"):
            registered_client_id(obj)

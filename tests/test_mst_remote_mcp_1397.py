import unittest
from scripts.mst_remote_mcp_dcr1199 import registered_client_id, RegistrationDenied

class DirectRegisteredClientIdentityTests(unittest.TestCase):
    def test_reject_alias_object_key_and_client_id(self):
        class ObjectAlias(dict):
            pass
        class TextAlias(str):
            pass
        for obj in (None, ObjectAlias(client_id="fixture"), {TextAlias("client_id"): "fixture"}):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_RESPONSE_INVALID"):
                registered_client_id(obj)
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_CLIENT_ID_DENIED"):
            registered_client_id({"client_id": TextAlias("fixture")})
        self.assertEqual(registered_client_id({"client_id": "fixture"}), "fixture")

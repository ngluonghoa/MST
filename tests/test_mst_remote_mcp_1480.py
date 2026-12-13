import json
import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, registered_client_id, registration_response

class RegistrationErrorEnvelopeTests(unittest.TestCase):
    def test_error_fields_deny_identity(self):
        for key in ("error","error_description","error_uri"):
            obj = {"client_id":"reviewed", key:"denied"}
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_RESPONSE_DENIED"):
                registered_client_id(obj)
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_RESPONSE_DENIED"):
                registration_response(201,"application/json",json.dumps(obj).encode())
        self.assertEqual(registered_client_id({"client_id":"reviewed"}),"reviewed")

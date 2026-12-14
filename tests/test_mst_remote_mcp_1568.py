import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, prepare_registration, registered_client
from test_mst_remote_mcp_1205 import binding


class IncompleteRegistrationIntentTests(unittest.TestCase):
    def test_missing_required_fields(self):
        for field in ("body","endpoint","binding"):
            intent = prepare_registration(binding())
            object.__delattr__(intent,field)
            with self.assertRaisesRegex(RegistrationDenied,"REGISTRATION_INTENT_MISMATCH"):
                registered_client(intent,201,"application/json",b"invalid")

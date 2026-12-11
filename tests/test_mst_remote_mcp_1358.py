import unittest

from scripts.mst_remote_mcp_observed1244 import require_client, ObservedDenied
from test_mst_remote_mcp_1248 import registered


class ObservedRegistrationIntentWireTests(unittest.TestCase):
    def test_equal_mutable_registration_wire_denied(self):
        c = registered()
        object.__setattr__(c.intent, "body", bytearray(c.intent.body))
        with self.assertRaises(ObservedDenied):
            require_client(c)
        good = registered()
        self.assertIs(require_client(good), good)

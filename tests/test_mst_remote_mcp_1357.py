import unittest

from scripts.mst_remote_mcp_observed1244 import require_client, ObservedDenied
from test_mst_remote_mcp_1248 import registered


class ObservedClientConsumptionTests(unittest.TestCase):
    def test_mutated_client_identifier_is_denied(self):
        c = registered()
        object.__setattr__(c.client, "client_id", "bad\n")
        with self.assertRaises(ObservedDenied):
            require_client(c)
        valid = registered()
        self.assertIs(require_client(valid), valid)

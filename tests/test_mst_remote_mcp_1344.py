import json
import unittest

from scripts.mst_remote_mcp_dnse1229 import qualify_metadata, QualificationDenied
from test_mst_remote_mcp_1229 import observation
from test_mst_remote_mcp_1233 import raw


class DnseObservationConsumptionTests(unittest.TestCase):
    def test_mutated_authority_or_equal_integer_capability_denied(self):
        for flag in ("authenticated", "trading_authorized", "refresh_token"):
            o = observation()
            object.__setattr__(o.capabilities if flag == "refresh_token" else o, flag, 1)
            r, a = raw()
            with self.assertRaises(QualificationDenied):
                qualify_metadata(o, json.dumps(r).encode(), json.dumps(a).encode())

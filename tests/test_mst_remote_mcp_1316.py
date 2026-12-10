import json
import unittest

from scripts.mst_remote_mcp_dcr1199 import RegistrationGuard, RegistrationDenied, prepare_registration
from test_mst_remote_mcp_1208 import binding, body


class StandaloneRegistrationPinTests(unittest.TestCase):
    def test_coherent_intent_rewrite_is_terminal(self):
        g = RegistrationGuard(binding())
        p = g.begin()
        object.__setattr__(p.binding, "redirect_uri", "https://example.org/changed")
        object.__setattr__(p, "body", prepare_registration(p.binding).body)
        response = json.loads(p.body)
        response["client_id"] = "fictional-client"
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_BINDING_DRIFT"):
            g.complete(p, 201, "application/json", json.dumps(response).encode())
        with self.assertRaises(RegistrationDenied):
            g.begin()

    def test_pre_begin_binding_drift_does_not_retry(self):
        b = binding()
        g = RegistrationGuard(b)
        object.__setattr__(b.policy.endpoints, "token_endpoint", "https://ai.vcbs.com.vn/other-token")
        with self.assertRaises(RegistrationDenied):
            g.begin()
        with self.assertRaises(RegistrationDenied):
            g.begin()
        h = RegistrationGuard(binding())
        self.assertEqual(h.complete(h.begin(), 201, "application/json", body()).client_id,
                         "fictional-client")

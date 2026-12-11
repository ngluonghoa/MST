import unittest
import json

from scripts.mst_remote_mcp_dcr1199 import (RedirectBinding, RegistrationPolicy,
    RegistrationDenied, prepare_registration, registered_client)
from test_mst_remote_mcp_1200 import policy, REDIRECT


class RegistrationBindingConsumptionTests(unittest.TestCase):
    def test_mutated_registration_endpoint_and_redirect_are_denied_before_wire(self):
        b = RedirectBinding(policy(), REDIRECT)
        object.__setattr__(b.policy.endpoints, "registration_endpoint", "https://example.invalid/register")
        with self.assertRaises(RegistrationDenied):
            prepare_registration(b)
        b = RedirectBinding(policy(), REDIRECT)
        object.__setattr__(b, "redirect_uri", "http://example.invalid/callback")
        with self.assertRaises(RegistrationDenied):
            prepare_registration(b)

    def test_mutable_equal_body_cannot_be_accepted_as_exact_intent(self):
        b = RedirectBinding(policy(), REDIRECT)
        good = prepare_registration(b)
        response = json.loads(good.body)
        response["client_id"] = "fictional-client"
        body = json.dumps(response).encode()
        self.assertEqual(registered_client(good, 201, "application/json", body).client_id,
                         "fictional-client")
        object.__setattr__(good, "body", bytearray(good.body))
        with self.assertRaises(RegistrationDenied):
            registered_client(good, 201, "application/json", body)

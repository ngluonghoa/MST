import unittest
import json

from scripts.mst_remote_mcp_oauth1169 import CallbackCode, OAuthDenied, new_session, prepare_code_exchange
from scripts.mst_remote_mcp_token1179 import TokenPolicy, TokenDenied, initial_lease
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class CallbackCodeConsumptionTests(unittest.TestCase):
    def test_invalid_mutated_code_is_never_serialized_or_accepted_for_token(self):
        client = fixture_client()
        body = json.dumps({"access_token":"fixture-access", "token_type":"Bearer",
                           "scope":"market.read", "expires_in":60}).encode()
        policy = TokenPolicy(client, "market.read", False)
        for invalid in ("", "bad\ncode", "x" * 2049):
            result = CallbackCode(new_session(client, NOW), "fixture")
            object.__setattr__(result, "code", invalid)
            with self.assertRaises(OAuthDenied):
                prepare_code_exchange(result, NOW)
            with self.assertRaises(TokenDenied):
                initial_lease(policy, result, body, NOW)
        good = CallbackCode(new_session(client, NOW), "fixture")
        self.assertIn(b"code=fixture", prepare_code_exchange(good, NOW).body)
        self.assertEqual(initial_lease(policy, good, body, NOW).generation, 0)

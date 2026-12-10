import unittest
from urllib.parse import urlencode

from scripts.mst_remote_mcp_oauth1169 import CallbackConsumer, OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


def callback(s):
    return s.client.redirect_uri + "?" + urlencode({"state": s.state, "code": "fixture-code", "iss": s.client.issuer})


class StandaloneCallbackPinTests(unittest.TestCase):
    def test_state_or_redirect_rewrite_cannot_retarget_consumer(self):
        for field in ("state", "redirect_uri"):
            s = new_session(fixture_client(), NOW)
            c = CallbackConsumer(s)
            if field == "state":
                object.__setattr__(s, field, "A" * 43)
            else:
                object.__setattr__(s.client, field, "https://callback.example.test/other")
            with self.assertRaisesRegex(OAuthDenied, "CALLBACK_BINDING_DRIFT"):
                c.consume(callback(s), NOW)
            with self.assertRaises(OAuthDenied):
                c.consume(callback(s), NOW)

    def test_unchanged_callback_one_use(self):
        s = new_session(fixture_client(), NOW)
        c = CallbackConsumer(s)
        self.assertEqual(c.consume(callback(s), NOW).code, "fixture-code")
        with self.assertRaises(OAuthDenied):
            c.consume(callback(s), NOW)

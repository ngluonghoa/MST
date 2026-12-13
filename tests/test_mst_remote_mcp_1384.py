import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, callback_uri


class ExactCallbackUriTests(unittest.TestCase):
    def test_callback_uri_alias_cannot_override_text_boundary(self):
        class UriAlias(str):
            def isascii(self):
                raise AssertionError("must not inspect coercive URI")

        value = "https://callback.example.test/mst/oauth"
        with self.assertRaisesRegex(OAuthDenied, "CALLBACK_URI_DENIED"):
            callback_uri(UriAlias(value))
        self.assertEqual(callback_uri(value), value)

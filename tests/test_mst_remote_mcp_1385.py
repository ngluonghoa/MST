import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, pkce_challenge


class ExactPkceVerifierTests(unittest.TestCase):
    def test_valid_looking_alias_cannot_hash_different_bytes(self):
        class VerifierAlias(str):
            def encode(self, *args, **kwargs):
                return b"b" * 43

        with self.assertRaisesRegex(OAuthDenied, "PKCE_VERIFIER_DENIED"):
            pkce_challenge(VerifierAlias("a" * 43))
        self.assertEqual(len(pkce_challenge("a" * 43)), 43)

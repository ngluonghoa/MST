import unittest
from scripts.mst_remote_mcp_evidence1239 import build_bundle, verify_bundle, canonical_bytes, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError

class BundleCheckoutIdentityTests(unittest.TestCase):
    def test_checkout_alias_is_denied_before_reader(self):
        class CheckoutAlias(str):
            pass
        calls = []
        def unavailable(url, provider):
            calls.append(url)
            raise DiscoveryError("FIXTURE_HOLD")
        sha = "a" * 40
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_RUN_IDENTITY_DENIED"):
            build_bundle(123, 1, CheckoutAlias(sha), unavailable)
        self.assertEqual(calls, [])
        body = canonical_bytes(build_bundle(123, 1, sha, unavailable))
        self.assertEqual(len(verify_bundle(body, 123, 1, sha)), 3)
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_RUN_IDENTITY_DENIED"):
            verify_bundle(body, 123, 1, CheckoutAlias(sha))

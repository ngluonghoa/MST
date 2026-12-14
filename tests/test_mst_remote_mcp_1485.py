import unittest
from scripts.mst_remote_mcp_observed1244 import ObservedBundle, ObservedDenied, require_bundle
from test_mst_remote_mcp_1244 import bundle

class ObservedIncompleteBundleTests(unittest.TestCase):
    def test_missing_field_denied(self):
        b = bundle()
        object.__delattr__(b,"body")
        with self.assertRaisesRegex(ObservedDenied,"OBSERVED_BUNDLE_DENIED"):
            require_bundle(b)
        self.assertIsInstance(require_bundle(bundle()), ObservedBundle)

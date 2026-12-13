import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_observed1244 import require_bundle, ObservedDenied
from test_mst_remote_mcp_1244 import bundle


class PublicObservationIdentityTests(unittest.TestCase):
    def test_equal_subclass_checkout_and_body_denied(self):
        class Text(str):
            pass

        class Blob(bytes):
            pass

        b = bundle()
        for bad in (replace(b, checkout=Text(b.checkout)), replace(b, body=Blob(b.body))):
            with self.assertRaises(ObservedDenied):
                require_bundle(bad)
        self.assertEqual(require_bundle(b), b)

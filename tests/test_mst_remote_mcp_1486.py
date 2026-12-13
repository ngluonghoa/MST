import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import ObservedDenied, require_qualified
from test_mst_remote_mcp_1246 import qualified

class ObservedQualificationShapeTests(unittest.TestCase):
    def test_invalid_nested_provider_denied(self):
        q = qualified()
        with self.assertRaises(ObservedDenied):
            require_qualified(replace(q,observed=None))
        self.assertEqual(require_qualified(q),q)

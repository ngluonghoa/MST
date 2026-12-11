import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_observed1244 import require_qualified, qualify_observed, ObservedDenied
from test_mst_remote_mcp_1246 import qualified


class ObservedQualificationWireTests(unittest.TestCase):
    def test_equal_subclass_wire_and_url_denied(self):
        class Blob(bytes):
            pass

        class Text(str):
            pass

        q = qualified()
        with self.assertRaises(ObservedDenied):
            require_qualified(replace(q, resource=Blob(q.resource)))
        o = q.observed
        with self.assertRaises(ObservedDenied):
            qualify_observed(o, Text(o.resource_url), q.resource, o.authorization_url, q.authorization)
        self.assertEqual(require_qualified(q), q)

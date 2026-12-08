import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_evidence1239 import *
from test_mst_remote_mcp_1239 import reader
class ProjectionTests(unittest.TestCase):
    def test_sanitized_public_fields_only(self):
        r,a=selected_public_metadata("DNSE",reader)
        a.metadata["unknown_remote_field"]="not-to-export"
        p=public_projection("DNSE",r,a)
        self.assertNotIn(b"not-to-export",canonical_bytes(p))
        self.assertFalse(p["authenticated"])
        self.assertEqual(p["authorization"]["grant_types_supported"],["authorization_code","refresh_token"])
        with self.assertRaises(EvidenceDenied):
            public_projection("DNSE",replace(r,url="https://example.org/"),a)

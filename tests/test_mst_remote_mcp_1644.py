import unittest
from scripts.mst_remote_mcp_dnse1229 import registration_binding, QualificationDenied
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1234 import REDIRECT

class IncompleteQualificationTests(unittest.TestCase):
    def test_missing_fields_fixed_denial(self):
        for name in ("observation", "endpoints", "capabilities"):
            q = qualified()
            object.__delattr__(q, name)
            with self.assertRaisesRegex(QualificationDenied, "DNSE_QUALIFICATION_DENIED"):
                registration_binding(q, REDIRECT)

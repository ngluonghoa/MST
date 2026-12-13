import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_dnse1229 import registration_binding, QualificationDenied
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1234 import REDIRECT


class DnseQualificationTypeTests(unittest.TestCase):
    def test_equal_integer_capability_and_mutated_observation_denied(self):
        q = qualified()
        with self.assertRaises(QualificationDenied):
            registration_binding(replace(q, capabilities=replace(q.capabilities, public_client=1)), REDIRECT)
        object.__setattr__(q.observation, "authenticated", True)
        with self.assertRaises(QualificationDenied):
            registration_binding(q, REDIRECT)

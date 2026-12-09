import unittest
from scripts.mst_remote_mcp_binding1294 import rules_snapshot, BindingDenied
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule

class RuleSnapshotTests(unittest.TestCase):
    def test_exact_rule_values_and_type_revalidation(self):
        r=ArgumentRule("symbol","string",("FIXTURE",))
        before=rules_snapshot((r,))
        object.__setattr__(r,"allowed",("OTHER",))
        self.assertNotEqual(before,rules_snapshot((r,)))
        with self.assertRaises(BindingDenied):
            rules_snapshot((r,r))
        object.__setattr__(r,"allowed",(True,))
        with self.assertRaises(BindingDenied):
            rules_snapshot((r,))

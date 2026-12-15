import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, rules_snapshot
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule


class IncompleteArgumentRuleTests(unittest.TestCase):
    def test_missing_rule_fields_are_rejected(self):
        for missing in ("name", "kind", "allowed"):
            rule = ArgumentRule("symbol", "string", ("FPT",))
            self.assertEqual(rules_snapshot((rule,)), (("symbol", "string", ("FPT",)),))
            object.__delattr__(rule, missing)
            with self.assertRaisesRegex(BindingDenied, "BINDING_RULES_DENIED"):
                rules_snapshot((rule,))

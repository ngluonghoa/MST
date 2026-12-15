import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, RuntimeDenied, validate_arguments


class ArgumentKeyVocabularyTests(unittest.TestCase):
    def test_direct_keys_remain_in_reviewed_identifier_domain(self):
        rules = (ArgumentRule("symbol", "string", ("FPT",)),)
        self.assertEqual(validate_arguments(rules, {"symbol": "FPT"}), {"symbol": "FPT"})
        for name in ("x" * 65537, "bad name", "", "a.b"):
            with self.assertRaisesRegex(RuntimeDenied, "ARGUMENTS_DENIED"):
                validate_arguments(rules, {name: "FPT"})

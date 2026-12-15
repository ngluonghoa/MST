import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, RuntimeDenied, validate_arguments


class ArgumentValueDomainTests(unittest.TestCase):
    def test_direct_values_obey_reviewed_scalar_domain(self):
        rules = (ArgumentRule("symbol", "string", ("FPT",)),
                 ArgumentRule("limit", "integer", (1, 2**53 - 1)))
        self.assertEqual(validate_arguments(rules, {"symbol": "FPT", "limit": 1}),
                         {"symbol": "FPT", "limit": 1})
        for args in ({"symbol": "x" * 65537, "limit": 1},
                     {"symbol": "FPT", "limit": 2**50000}):
            with self.assertRaisesRegex(RuntimeDenied, "ARGUMENTS_DENIED"):
                validate_arguments(rules, args)

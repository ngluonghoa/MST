import unittest
from hashlib import sha256

from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, RuntimeDenied, validate_arguments, encode_message
from scripts.mst_remote_mcp_schema1264 import SchemaDenied, require_schema_rules


class ArgumentRuleConsumptionTests(unittest.TestCase):
    def test_mutated_boolean_allowlist_cannot_authorize_equal_integer(self):
        r = ArgumentRule("limit", "integer", (1,))
        object.__setattr__(r, "allowed", (True,))
        with self.assertRaises(RuntimeDenied):
            validate_arguments((r,), {"limit": 1})
        body = encode_message({"type": "object", "properties": {"limit": {"type": "integer"}}})
        with self.assertRaises(SchemaDenied):
            require_schema_rules(body, sha256(body).hexdigest(), (r,))

    def test_mutated_string_allowlist_and_name_denied(self):
        for attr, bad in (("allowed", ("bad\n",)), ("kind", "anything"), ("name", "bad-name")):
            r = ArgumentRule("symbol", "string", ("FPT",))
            object.__setattr__(r, attr, bad)
            with self.assertRaises(RuntimeDenied):
                validate_arguments((r,), {r.name: r.allowed[0]})
        self.assertEqual(validate_arguments((ArgumentRule("limit", "integer", (1,)),), {"limit": 1}),
                         {"limit": 1})

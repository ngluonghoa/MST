import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, RuntimeDenied, validate_arguments

class InteroperableIntegerRuleTests(unittest.TestCase):
    def test_exact_json_integer_boundary(self):
        bound=2**53-1
        rule=ArgumentRule("limit","integer",(-bound,bound))
        for value in (-bound,bound):
            self.assertEqual(validate_arguments((rule,),{"limit":value}),{"limit":value})
        for value in (-bound-1,bound+1):
            with self.assertRaisesRegex(RuntimeDenied,"ARGUMENT_RULE_INVALID"):
                ArgumentRule("limit","integer",(value,))

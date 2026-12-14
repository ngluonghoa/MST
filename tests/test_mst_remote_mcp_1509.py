import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, RuntimeDenied, validate_arguments

class ArgumentCardinalityTests(unittest.TestCase):
    def test_exact_count(self):
        rules=(ArgumentRule("limit","integer",(1,)),)
        self.assertEqual(validate_arguments(rules,{"limit":1}),{"limit":1})
        for args in ({}, {"limit":1,"other":1}, {str(i):i for i in range(1000)}):
            with self.assertRaisesRegex(RuntimeDenied,"ARGUMENTS_DENIED"):
                validate_arguments(rules,args)

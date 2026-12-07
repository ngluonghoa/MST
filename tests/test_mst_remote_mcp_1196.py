import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ArgumentRule, validate_arguments

class ArgumentTests(unittest.TestCase):
    def test_exact_scalars(self):
        r=(ArgumentRule("symbol","string",("FPT","HPG")),ArgumentRule("limit","integer",(1,2)))
        self.assertEqual(validate_arguments(r,{"symbol":"FPT","limit":2}),{"symbol":"FPT","limit":2})
        for a in ({"symbol":"FPT","limit":True},{"symbol":"DCM","limit":2},{"symbol":"FPT","limit":3},{"symbol":"FPT","limit":1,"trade":1}):
            with self.assertRaises(RuntimeDenied):validate_arguments(r,a)


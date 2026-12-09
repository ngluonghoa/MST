import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_result1284 import content_matches, ResultDenied
from scripts.mst_remote_mcp_runtime1189 import encode_message

class RepresentationParityTests(unittest.TestCase):
    def test_order_independent_but_typed_exact_agreement(self):
        data={"a":[1,True],"b":"x"}
        self.assertEqual(content_matches(data,{"b":"x","a":[1,True]}),sha256(encode_message(data)).hexdigest())
        for other in ({"a":[1.0,True],"b":"x"},{"a":[1,1],"b":"x"},{"a":[1,True],"b":"y"}):
            with self.assertRaises(ResultDenied):
                content_matches(data,other)

import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import load_output, OutputDenied

class OutputIdentityTests(unittest.TestCase):
    def test_exact_digest_and_canonical_root(self):
        b=encode_message({"type":"object"})
        self.assertEqual(load_output(b,sha256(b).hexdigest()),{"type":"object"})
        for raw,digest in ((b,"0"*64),(b'{"type": "object"}',None),(b'{"type":"array"}',None)):
            with self.assertRaises(OutputDenied):
                load_output(raw,digest or sha256(raw).hexdigest())

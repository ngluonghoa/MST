import unittest
from scripts.mst_remote_mcp_result1284 import decode_text_object, ResultDenied

class TextJsonTests(unittest.TestCase):
    def test_json_object_duplicate_and_nonfinite_denied(self):
        self.assertEqual(decode_text_object(b' {"v": 1} '),{"v":1})
        for body in (b'{"v":1,"v":2}',b'{"v":NaN}',b'{"v":1e999}',b'[]',b'{} {}',b'\xff'):
            with self.assertRaises(ResultDenied):
                decode_text_object(body)

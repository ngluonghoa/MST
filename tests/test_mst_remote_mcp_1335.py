import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message


class JsonKeyIdentityTests(unittest.TestCase):
    def test_numeric_boolean_and_nested_keys_are_not_coerced(self):
        for value in ({1: "x"}, {True: "x"}, {"nested": [{None: "x"}]}):
            with self.assertRaises(RuntimeDenied):
                encode_message(value)

    def test_string_key_round_trip(self):
        self.assertEqual(encode_message({"nested": [{"1": "x"}]}), b'{"nested":[{"1":"x"}]}')

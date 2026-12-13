import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message


class ExactWireEncodingTests(unittest.TestCase):
    def test_reject_nonexact_containers_and_invalid_unicode(self):
        class MappingAlias(dict):
            pass

        class TextAlias(str):
            pass

        class ListAlias(list):
            pass

        for value in (MappingAlias(x=1), {"x": MappingAlias(y=1)},
                      {"x": ListAlias([1])}, {"x": TextAlias("fixture")},
                      {"x": "\ud800"}, {"\udfff": 1}):
            with self.subTest(kind=type(value).__name__):
                with self.assertRaises(RuntimeDenied):
                    encode_message(value)
        self.assertEqual(decode_message(encode_message({"x": ("valid", 1)})),
                         {"x": ["valid", 1]})

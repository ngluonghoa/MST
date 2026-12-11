import unittest

from scripts.mst_remote_mcp_discovery1159 import discover_provider


class MetadataReaderShapeTests(unittest.TestCase):
    def test_nonobject_reader_result_is_fixed_hold_not_fallback(self):
        calls = []

        def reader(url, provider):
            calls.append(url)
            return []

        result = discover_provider("DNSE", reader)
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["reason"], "METADATA_OBJECT_REQUIRED")
        self.assertEqual(len(calls), 1)
        self.assertIs(result["authenticated"], False)

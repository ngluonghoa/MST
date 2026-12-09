import unittest
from scripts.mst_remote_mcp_result1284 import metadata_presence, ResultDenied

class ResultMetadataTests(unittest.TestCase):
    def test_metadata_extensions_not_interpreted(self):
        self.assertFalse(metadata_presence({}))
        self.assertTrue(metadata_presence({"_meta":{}}))
        for value in (None,[],{"hint":"private"}):
            with self.assertRaises(ResultDenied) as exc:
                metadata_presence({"_meta":value})
            self.assertNotIn("private",str(exc.exception))

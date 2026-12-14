import unittest
from scripts.mst_remote_mcp_result1284 import metadata_presence, ResultDenied

class DirectMetadataErrorTests(unittest.TestCase):
    def test_error_precedes_metadata_assertion(self):
        self.assertTrue(metadata_presence({"isError":False,"_meta":{}}))
        for bad in (True,1,None):
            with self.assertRaisesRegex(ResultDenied,"RESULT_ERROR_DENIED"):
                metadata_presence({"isError":bad,"_meta":{}})

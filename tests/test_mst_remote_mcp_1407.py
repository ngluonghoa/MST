import unittest
from scripts.mst_remote_mcp_result1284 import metadata_presence, ResultDenied

class DirectMetadataEnvelopeTests(unittest.TestCase):
    def test_nonexact_envelope_cannot_bypass_metadata_check(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        for result in ([], Alias(), {Key("_meta"): {}}):
            with self.assertRaisesRegex(ResultDenied, "RESULT_METADATA_UNSUPPORTED"):
                metadata_presence(result)
        self.assertFalse(metadata_presence({}))
        self.assertTrue(metadata_presence({"_meta": {}}))

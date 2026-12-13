import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, array_children

class OutputItemVocabularyTests(unittest.TestCase):
    def test_item_vocabulary_before_empty_projection(self):
        for item in ({"type":"unknown"}, {"type":"integer","multipleOf":2}):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_VOCABULARY_DENIED"):
                array_children({"type":"array","items":item}, [])
        item = {"type":"integer"}
        self.assertEqual(array_children({"type":"array","items":item}, [1]), ((item,1),))

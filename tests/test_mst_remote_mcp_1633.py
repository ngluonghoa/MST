import unittest
from unittest.mock import Mock
from threading import Lock
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, ReviewedReadTool
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
class ReviewRuleNamesTests(unittest.TestCase):
    def test_malformed_name_denied_before_hash(self):
        runtime = object.__new__(ObservedRuntime)
        runtime._lock = Lock()
        runtime._expect = Mock()
        runtime._live = Mock()
        runtime._require_inventory_pin = Mock()
        tool = ReviewedReadTool("DNSE", "read", "b" * 64)
        for bad in ([], "x" * 65):
            rule = ArgumentRule("symbol", "string", ("FPT",))
            object.__setattr__(rule, "name", bad)
            with self.assertRaisesRegex(ObservedRuntimeDenied, "RUNTIME_REVIEW_DENIED"):
                runtime.review_tool(tool, (rule,), None)

import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, require_reviewed_tool
from test_mst_remote_mcp_1195 import reviewed_fixture


class StandaloneProviderBindingTests(unittest.TestCase):
    def test_equal_provider_alias_is_not_exact_review_identity(self):
        class ProviderAlias(str):
            pass

        class AlwaysEqual:
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        review, inventory = reviewed_fixture()
        for provider in (ProviderAlias("SSI"), AlwaysEqual()):
            with self.assertRaisesRegex(RuntimeDenied, "TOOL_REVIEW_UNVERIFIED"):
                require_reviewed_tool(review, provider, inventory)
        require_reviewed_tool(review, "SSI", inventory)

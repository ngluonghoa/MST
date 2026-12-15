import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, _require_token_extensions


class TokenExtensionWireTests(unittest.TestCase):
    def test_ignored_extensions_cannot_exceed_compact_wire_domain(self):
        _require_token_extensions({"access_token": "synthetic", "vendor": [False, 1.25]})
        for extension in ({"x": "é" * 12000}, [False] * 15000):
            with self.assertRaisesRegex(TokenDenied, "TOKEN_RESPONSE_INVALID"):
                _require_token_extensions({"vendor": extension})

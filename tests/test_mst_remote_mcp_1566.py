import unittest
from scripts.mst_remote_mcp_oauth1169 import CallbackCode, OAuthDenied, new_session, prepare_code_exchange
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class IncompleteCallbackCodeTests(unittest.TestCase):
    def test_missing_session_or_code(self):
        for field in ("session","code"):
            result = CallbackCode(new_session(fixture_client(),NOW),"fictional-code")
            object.__delattr__(result,field)
            with self.assertRaisesRegex(OAuthDenied,"CALLBACK_CODE_REQUIRED"):
                prepare_code_exchange(result,NOW)

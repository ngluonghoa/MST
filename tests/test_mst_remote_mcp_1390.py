import unittest

from scripts.mst_remote_mcp_oauth1169 import CallbackCode, OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class ExactCallbackCodeConstructorTests(unittest.TestCase):
    def test_equal_code_alias_is_not_valid_callback_record(self):
        class CodeAlias(str):
            pass

        session = new_session(fixture_client(), NOW)
        with self.assertRaisesRegex(OAuthDenied, "CALLBACK_CODE_DENIED"):
            CallbackCode(session, CodeAlias("fixture"))
        self.assertEqual(CallbackCode(session, "fixture").code, "fixture")

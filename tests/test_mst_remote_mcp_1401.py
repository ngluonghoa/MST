import unittest
from scripts.mst_remote_mcp_evidence1239 import verify_receipt, EvidenceDenied

class HoldReceiptIdentityTests(unittest.TestCase):
    def test_no_coercive_hold_receipt(self):
        class AlwaysEqual:
            def __eq__(self, other):
                return True
            def __ne__(self, other):
                return False
        class TextAlias(str):
            pass
        hold = {"provider": "DNSE", "status": "HOLD", "reason": "PUBLIC_METADATA_UNQUALIFIED"}
        self.assertEqual(verify_receipt(hold, "DNSE"), hold)
        for value in (AlwaysEqual(), TextAlias("HOLD")):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_RECEIPT_DENIED"):
                verify_receipt(dict(hold, status=value), "DNSE")

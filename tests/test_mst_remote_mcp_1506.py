import unittest
from scripts.mst_remote_mcp_evidence1239 import metadata_receipt, verify_receipt
from test_mst_remote_mcp_1239 import reader

class DetachedReceiptTests(unittest.TestCase):
    def test_hold_and_projection_are_detached(self):
        hold={"provider":"DNSE","status":"HOLD","reason":"PUBLIC_METADATA_UNQUALIFIED"}
        h=verify_receipt(hold,"DNSE")
        hold["status"]="changed"
        self.assertEqual(h["status"],"HOLD")
        receipt=metadata_receipt("DNSE",reader)
        p=verify_receipt(receipt,"DNSE")
        self.assertEqual(p,receipt["projection"])
        receipt["projection"]["resource"]["authorization_servers"].clear()
        self.assertTrue(p["resource"]["authorization_servers"])

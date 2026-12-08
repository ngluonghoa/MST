import unittest
from copy import deepcopy
from scripts.mst_remote_mcp_evidence1239 import *
from test_mst_remote_mcp_1239 import reader
class ReceiptTests(unittest.TestCase):
    def test_revalidate_and_fail_closed(self):
        r=metadata_receipt("DNSE",reader)
        self.assertEqual(verify_receipt(r,"DNSE")["provider"],"DNSE")
        for k,v in (("trading_authorized",True),("resource_url","https://example.org/")):
            x=deepcopy(r)
            x["projection"][k]=v
            with self.assertRaises(EvidenceDenied):
                verify_receipt(x,"DNSE")
        with self.assertRaises(EvidenceDenied):
            verify_receipt(dict(r,projection_sha256="0"*64),"DNSE")
    def test_hold_redacts(self):
        def denied(url,p): raise DiscoveryError("secret-remote-text")
        self.assertEqual(verify_receipt(metadata_receipt("DNSE",denied),"DNSE")["status"],"HOLD")

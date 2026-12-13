import unittest
from scripts.mst_remote_mcp_evidence1239 import metadata_receipt, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError

class DirectReceiptProviderTests(unittest.TestCase):
    def test_unknown_provider_cannot_be_exported_as_hold(self):
        class Text(str):
            pass
        seen = []
        def reader(url, provider):
            seen.append(url)
            raise DiscoveryError("fixture")
        for name in ("unreviewed", Text("DNSE"), None):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_RECEIPT_DENIED"):
                metadata_receipt(name, reader)
        self.assertEqual(seen, [])
        self.assertEqual(metadata_receipt("DNSE", reader),
                         {"provider": "DNSE", "status": "HOLD", "reason": "PUBLIC_METADATA_UNQUALIFIED"})

from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Kind856,Artifact856,inventory856


def artifacts856():
    return (Artifact856(Kind856.AUDIT,"audit",b"fixture audit"),
            Artifact856(Kind856.EVENT,"event",b"fixture event"))


class Inventory856Tests(unittest.TestCase):
    def test_deterministic_content_addresses(self):
        a,b = artifacts856()
        self.assertEqual(inventory856((a,b)),inventory856((b,a)))
        self.assertNotEqual(a.digest,replace(a,content=b"changed").digest)
        for bad in ((),(a,a),(a,None)):
            with self.assertRaises(ValueError):
                inventory856(bad)
        for changes in ({"kind":"EVENT"},{"content":b""},{"content":bytearray(b"x")},
                        {"artifact_id":""}):
            with self.assertRaises(ValueError):
                replace(a,**changes)

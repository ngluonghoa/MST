from dataclasses import replace
from hashlib import sha256
import unittest
from swing_trading.synthetic_manifest849 import Input855
from test_synthetic_manifest854 import manifest854


def input855():
    data = b"fixture-only"
    m = manifest854()
    return Input855(replace(m,dataset=replace(m.dataset,dataset_digest=sha256(data).hexdigest())),data)


class Input855Tests(unittest.TestCase):
    def test_exact_immutable_input_bytes(self):
        i = input855()
        self.assertEqual(i.digest,input855().digest)
        for bad in (b"",b"changed",bytearray(i.dataset_bytes)):
            with self.assertRaises(ValueError):
                replace(i,dataset_bytes=bad)
        with self.assertRaises(ValueError):
            Input855(None,b"a")

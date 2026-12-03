from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Case869, Fixture870


def fixture870(case=Case869.BT01, fixture_id="fixture"):
    return Fixture870(case, fixture_id, b"input", b"expected")


class Fixture870Tests(unittest.TestCase):
    def test_expected_and_input_exact_identity(self):
        f = fixture870()
        self.assertNotEqual(f.digest, replace(f, expected_bytes=b"different").digest)
        self.assertNotEqual(f.digest, replace(f, input_bytes=b"different").digest)
        for changes in ({"input_bytes":bytearray(b"input")},{"expected_bytes":b""},
                        {"case":"BT-01"},{"fixture_id":""}):
            with self.assertRaises(ValueError):
                replace(f, **changes)

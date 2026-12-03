import unittest
from swing_trading.synthetic_gates869 import Case869, scope869


class Cases869Tests(unittest.TestCase):
    def test_exact_source_registry(self):
        self.assertEqual(tuple(c.value for c in Case869), tuple(f"BT-{i:02}" for i in range(1,17)))
        self.assertEqual(len({scope869(c) for c in Case869}), 16)
        self.assertEqual(scope869(Case869.BT14), "REAL_DATA_COVERAGE")
        self.assertEqual(scope869(Case869.BT16), "HOLDOUT_FORWARD_RELEASE")
        with self.assertRaises(ValueError):
            scope869("BT-16")

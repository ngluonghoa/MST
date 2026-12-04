import unittest
from test_synthetic_benchmark_archive1110 import archive1110
from test_synthetic_benchmark_detail1127 import output_fixture1127
from swing_trading.synthetic_benchmark_detail1119 import verify1128


class DetailedVerify1128Tests(unittest.TestCase):
    def test_real_independent_rebuild(self):
        o = output_fixture1127()
        self.assertEqual(verify1128(archive1110(),o),o)
        with self.assertRaisesRegex(ValueError,"TYPED_DETAILED_OUTPUT"):
            verify1128(archive1110(),None)

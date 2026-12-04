import unittest
from functools import lru_cache
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_archive1109 import bound1114


@lru_cache(maxsize=1)
def bound_fixture1114():
    return bound1114(archive1110())


class BoundReview1114Tests(unittest.TestCase):
    def test_exact_manifest_fixture_and_review_identity(self):
        a = archive1110()
        b = bound_fixture1114()
        self.assertEqual(b.manifest_digest,a.manifest_input.manifest.digest)
        self.assertEqual(b.fixture_digest,b.review.input_digest)
        self.assertEqual(len(b.digest),64)
        self.assertEqual(b.decision,"NO_TRADE")
        self.assertFalse(b.historical_backtest_run)
        self.assertFalse(b.out_of_sample_verified)

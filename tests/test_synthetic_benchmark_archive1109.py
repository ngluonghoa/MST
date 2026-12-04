import unittest
from hashlib import sha256
from dataclasses import replace
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_archive1109 import fixture_bytes1109


class FixtureBytes1109Tests(unittest.TestCase):
    def test_exact_deterministic_synthetic_input_encoding(self):
        i = input1099()
        a = fixture_bytes1109(i)
        self.assertEqual(a,fixture_bytes1109(i))
        b = fixture_bytes1109(replace(i,policy=replace(i.policy,seed=i.policy.seed+1)))
        self.assertNotEqual(sha256(a).hexdigest(),sha256(b).hexdigest())
        with self.assertRaisesRegex(ValueError,"EXACT_REVIEW_INPUT"):
            fixture_bytes1109(None)

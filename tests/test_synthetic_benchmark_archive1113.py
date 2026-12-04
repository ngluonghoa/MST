import unittest
from dataclasses import replace
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_archive1109 import protocol1113


class ManifestProtocol1113Tests(unittest.TestCase):
    def test_seed_and_benchmark_must_match_exact_fixture(self):
        a = archive1110()
        m = a.manifest_input.manifest
        self.assertEqual(protocol1113(a),(a.review.study.benchmark.baseline_id,a.review.policy.seed))
        for p,pattern in ((replace(m.protocol,seed=m.protocol.seed+1),"EXACT_BOOTSTRAP_SEED"),
                          (replace(m.protocol,benchmarks=("foreign",)),"DECLARED_BASELINE_REQUIRED")):
            with self.assertRaisesRegex(ValueError,pattern):
                protocol1113(replace(a,manifest_input=replace(a.manifest_input,manifest=replace(m,protocol=p))))

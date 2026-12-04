import unittest
from functools import lru_cache
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_archive1109 import output1117
from swing_trading.synthetic_manifest849 import Kind856


@lru_cache(maxsize=1)
def output_fixture1117():
    a = archive1110()
    return output1117(a,a.manifest_input.manifest.study.stop)


class ReviewOutput1117Tests(unittest.TestCase):
    def test_existing_envelope_exact_counts_without_claiming_trade_logs(self):
        a = archive1110()
        o = output_fixture1117()
        self.assertEqual(o.inputs,a.manifest_input)
        self.assertEqual(dict(o.counts)[Kind856.AUDIT],1)
        self.assertEqual(sum(dict(o.counts).values()),1)
        self.assertEqual(len(o.digest),64)

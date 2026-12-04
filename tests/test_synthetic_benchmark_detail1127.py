import unittest
from functools import lru_cache
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_detail1119 import output1127
from swing_trading.synthetic_manifest849 import Kind856


@lru_cache(maxsize=1)
def output_fixture1127():
    a = archive1110()
    return output1127(a,a.manifest_input.manifest.study.stop)


class DetailedOutput1127Tests(unittest.TestCase):
    def test_complete_detailed_manifest(self):
        o = output_fixture1127()
        self.assertEqual(o.inputs,archive1110().manifest_input)
        self.assertEqual(dict(o.counts)[Kind856.AUDIT],2)
        self.assertGreater(dict(o.counts)[Kind856.TRADE],0)
        self.assertGreater(dict(o.counts)[Kind856.EVENT],0)
        self.assertEqual(sum(dict(o.counts).values()),len(o.artifacts))

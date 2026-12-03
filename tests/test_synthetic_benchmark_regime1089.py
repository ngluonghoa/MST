import unittest
from functools import lru_cache
from dataclasses import replace
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_benchmark1049 import Study1050, Benchmark1049
from swing_trading.synthetic_benchmark_regime1089 import PairedRegime1089


@lru_cache(maxsize=1)
def paired1089():
    s = chain_study1039()
    b = Benchmark1049("paired-regime-fixture-v1","e"*64,s.studies[0].protocol.frozen_utc)
    return PairedRegime1089(Study1050(s.chain,s.chain,b),s,s)


class MatchedRegime1089Tests(unittest.TestCase):
    def test_equal_observation_inventory_and_frozen_definition(self):
        p = paired1089()
        s = p.reference
        altered = replace(s,studies=(replace(s.studies[0],observations=()),)+s.studies[1:])
        with self.assertRaisesRegex(ValueError,"IDENTICAL_FROZEN_REGIME_EVIDENCE"):
            replace(p,reference=altered)
        self.assertEqual(p.primary.chain,p.study.primary)

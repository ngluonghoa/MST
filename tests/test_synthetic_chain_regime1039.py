import unittest
from dataclasses import replace
from datetime import timedelta
from functools import lru_cache
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_regime1019 import Study1021, Protocol1019, Observation1020, Regime1019
from swing_trading.synthetic_chain_regime1039 import ChainRegime1039


@lru_cache(maxsize=1)
def chain_study1039():
    chain = chain1032()
    frozen = chain.cycles[0].plan.buys.plan.config.frozen_utc
    protocol = Protocol1019("chain-regime-fixture-v1", "b"*64, frozen)
    studies = []
    for i, cycle in enumerate(chain.cycles):
        start = cycle.plan.buys.plan.config.frozen_utc
        end = cycle.plan.buys.plan.cutoff + timedelta(seconds=1)
        regime = (Regime1019.BULL, Regime1019.BEAR)[i]
        row = Observation1020(protocol.revision, f"cycle-{i}", start, end, start, regime)
        studies.append(Study1021(cycle.plan, protocol, (row,)))
    return ChainRegime1039(chain, tuple(studies))


class ChainStudy1039Tests(unittest.TestCase):
    def test_exact_cycle_order_and_common_predeclared_protocol(self):
        s = chain_study1039()
        with self.assertRaises(ValueError):
            replace(s, studies=tuple(reversed(s.studies)))
        with self.assertRaises(ValueError):
            replace(s, studies=s.studies[:1])
        b = s.studies[1]
        changed = replace(b, protocol=replace(b.protocol, definition_sha256="c"*64))
        with self.assertRaisesRegex(ValueError, "MST_1039_COMMON_FROZEN_PROTOCOL"):
            replace(s, studies=(s.studies[0], changed))

import unittest
from dataclasses import replace
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import evidence1040


class ChainEvidence1040Tests(unittest.TestCase):
    def test_same_identifier_cannot_rewrite_observation_across_cycles(self):
        s = chain_study1039()
        a,b = s.studies
        self.assertEqual(len(evidence1040(s)),2)
        b = replace(b, observations=(replace(b.observations[0], evidence_id=a.observations[0].evidence_id),))
        with self.assertRaisesRegex(ValueError, "MST_1040_IMMUTABLE_EVIDENCE"):
            evidence1040(replace(s, studies=(a,b)))

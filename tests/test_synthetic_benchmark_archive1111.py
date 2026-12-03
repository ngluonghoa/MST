import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_archive1109 import windows1111


class ManifestWindows1111Tests(unittest.TestCase):
    def test_declared_coverage_and_exact_cycle_inventory(self):
        a = archive1110()
        rows = windows1111(a)
        self.assertEqual(len(rows),len(a.review.study.primary.cycles))
        m = a.manifest_input.manifest
        end = rows[-1].end
        split = replace(m.protocol.split,holdout=replace(m.protocol.split.holdout,stop=end))
        bad = replace(m,study=replace(m.study,stop=end),protocol=replace(m.protocol,split=split))
        with self.assertRaisesRegex(ValueError,"EXACT_DECLARED_CYCLE_COVERAGE"):
            windows1111(replace(a,manifest_input=replace(a.manifest_input,manifest=bad)))
        with self.assertRaisesRegex(ValueError,"EXACT_ARCHIVE_INPUT"):
            windows1111(None)

import unittest
from dataclasses import replace
from test_synthetic_benchmark_archive1110 import archive1110
from swing_trading.synthetic_benchmark_archive1109 import instruments1112


class ManifestInstrument1112Tests(unittest.TestCase):
    def test_complete_book_scope_and_exclusions(self):
        a = archive1110()
        m = a.manifest_input.manifest
        rows = instruments1112(a)
        self.assertEqual(rows,m.study.universe)
        changed = replace(m,study=replace(m.study,exclusions=((rows[0],"fixture-excluded"),)))
        with self.assertRaisesRegex(ValueError,"EXACT_DECLARED_INSTRUMENT_SCOPE"):
            instruments1112(replace(a,manifest_input=replace(a.manifest_input,manifest=changed)))

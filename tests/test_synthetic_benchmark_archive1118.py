import unittest
from dataclasses import replace
from unittest.mock import patch
from test_synthetic_benchmark_archive1110 import archive1110
from test_synthetic_benchmark_archive1117 import output_fixture1117
from swing_trading.synthetic_benchmark_archive1109 import verify1118


class VerifyArchive1118Tests(unittest.TestCase):
    def test_independent_rebuild_contract_and_tamper(self):
        a,o = archive1110(),output_fixture1117()
        with self.assertRaisesRegex(ValueError,"EXACT_OUTPUT"):
            verify1118(a,None)
        with patch("swing_trading.synthetic_benchmark_archive1109.output1117",return_value=o) as rebuild:
            self.assertIs(verify1118(a,o),o)
            rebuild.assert_called_once_with(a,o.completed_at)
            bad = replace(o,artifacts=(replace(o.artifacts[0],content=b"tampered"),))
            with self.assertRaisesRegex(ValueError,"EXACT_REBUILT_OUTPUT"):
                verify1118(a,bad)

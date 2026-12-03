import json
import unittest
from dataclasses import replace
from test_synthetic_benchmark_archive1114 import bound_fixture1114
from swing_trading.synthetic_benchmark_archive1109 import audit1116
from swing_trading.synthetic_manifest849 import Kind856


class ArchiveAudit1116Tests(unittest.TestCase):
    def test_canonical_audit_and_no_historical_claim(self):
        b = bound_fixture1114()
        a = audit1116(b)
        self.assertEqual(a,audit1116(b))
        self.assertIs(a.kind,Kind856.AUDIT)
        d = json.loads(a.content)
        self.assertEqual(d["bound_digest"],b.digest)
        self.assertFalse(d["out_of_sample_verified"])
        self.assertFalse(d["historical_backtest_run"])
        self.assertEqual(d["decision"],"NO_TRADE")
        for change in ({"decision":"TRADE"},{"historical_backtest_run":True},{"out_of_sample_verified":True}):
            with self.assertRaisesRegex(ValueError,"NO_EXTERNAL_AUTHORITY"):
                audit1116(replace(b,**change))

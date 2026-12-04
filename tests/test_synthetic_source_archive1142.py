import unittest
from dataclasses import replace
from test_synthetic_source_archive1141 import plan_fixture1141
from swing_trading.synthetic_source_archive1139 import inventory1141,errors1142


class Errors1142Tests(unittest.TestCase):
    def test_source_error_not_empty_or_raw_payload(self):
        rows = inventory1141(plan_fixture1141())
        e = errors1142(rows)
        self.assertEqual({r.failure_class for r in e},{"DOWNSTREAM_UNAVAILABLE","UNCLASSIFIED_ERROR","FIXTURE_RESPONSE_REJECTED"})
        self.assertTrue(all(not r.provider_error_authenticated for r in e))
        with self.assertRaisesRegex(ValueError,"REBUILT_PROBE_OUTCOME"):
            errors1142((replace(rows[0],response_digest="0"*64),))

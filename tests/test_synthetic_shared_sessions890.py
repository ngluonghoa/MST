from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sessions889 import validate_scope890
from test_synthetic_shared_sessions889 import calendar889


class Scope890Tests(unittest.TestCase):
    def test_scope_and_no_cross_session_reuse(self):
        c = calendar889()
        validate_scope890(c)
        a,b = c.pools
        q = b.evidence.observations[0]
        e = replace(b.evidence,observations=(replace(q,observation_id=a.evidence.observations[0].observation_id),))
        for changed in (replace(b,evidence=e),replace(b,evidence=replace(b.evidence,
                      session=replace(b.evidence.session,calendar_revision="other")))):
            with self.assertRaises(ValueError):
                validate_scope890(replace(c,pools=(a,changed)))

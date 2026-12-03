from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Run849
from test_synthetic_temporal809 import day


def run849():
    return Run849("experiment","run","a"*40,day(0))


class Run849Tests(unittest.TestCase):
    def test_exact_run_and_code_revision(self):
        r = run849()
        self.assertEqual(r.code_sha,"a"*40)
        for changes in ({"experiment_id":""},{"run_id":""},{"code_sha":"main"},
                        {"code_sha":"A"*40},{"created_at":day(0).replace(tzinfo=None)}):
            with self.assertRaises(ValueError):
                replace(r,**changes)

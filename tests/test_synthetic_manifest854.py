from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Manifest854
from test_synthetic_manifest849 import run849
from test_synthetic_manifest850 import versions850
from test_synthetic_manifest851 import dataset851
from test_synthetic_manifest852 import study852
from test_synthetic_manifest853 import protocol853
from test_synthetic_temporal809 import day


def manifest854():
    return Manifest854(run849(),versions850(),dataset851(),study852(),protocol853())


class Manifest854Tests(unittest.TestCase):
    def test_manifest_digest_and_scope(self):
        m = manifest854()
        self.assertEqual(m.digest,manifest854().digest)
        self.assertNotEqual(m.digest,replace(m,versions=replace(m.versions,fee="v2")).digest)
        for changes in ({"run":replace(m.run,created_at=day(1))},
                        {"study":replace(m.study,stop=day(14))},
                        {"dataset":replace(m.dataset,coverage_stop=day(14))},
                        {"versions":None}):
            with self.assertRaises(ValueError):
                replace(m,**changes)

from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Dataset851
from test_synthetic_temporal809 import day


def dataset851():
    return Dataset851("fixture-provider","fixture-data","b"*64,day(0),day(20))


class Dataset851Tests(unittest.TestCase):
    def test_explicit_dataset_not_license(self):
        d = dataset851()
        self.assertFalse(d.source_rights_verified)
        for changes in ({"provider_id":""},{"dataset_id":""},{"dataset_digest":"bad"},
                        {"coverage_stop":day(0)},{"source_rights_verified":True},
                        {"synthetic_only":False}):
            with self.assertRaises(ValueError):
                replace(d,**changes)

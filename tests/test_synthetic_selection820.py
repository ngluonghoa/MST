from dataclasses import replace
import unittest
from swing_trading.synthetic_selection819 import Family820
from test_synthetic_temporal809 import day
from test_synthetic_temporal817 import selection817
from test_synthetic_selection819 import candidate819


def family820():
    return Family820(selection817(),(candidate819(),candidate819("candidate-b",2)),day(0))


class Family820Tests(unittest.TestCase):
    def test_frozen_family_and_objective(self):
        f = family820()
        self.assertEqual(f.digest,family820().digest)
        self.assertNotEqual(f.digest,replace(f,candidates=(candidate819(),candidate819("candidate-b",3))).digest)
        for changes in ({"declared_at":day(1)},{"objective":"WIN_RATE"},
                        {"candidates":f.candidates[:1]},
                        {"candidates":tuple(reversed(f.candidates))},
                        {"candidates":(candidate819(),candidate819("candidate-b"))}):
            with self.assertRaises(ValueError):
                replace(f,**changes)

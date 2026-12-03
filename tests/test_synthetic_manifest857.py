from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Kind856,Output857
from test_synthetic_manifest855 import input855
from test_synthetic_manifest856 import artifacts856
from test_synthetic_temporal809 import day


def output857():
    a = artifacts856()
    return Output857(input855(),a,tuple((k,sum(x.kind is k for x in a)) for k in Kind856),day(15))


class Output857Tests(unittest.TestCase):
    def test_explicit_zero_counts_and_audit(self):
        o = output857()
        self.assertEqual(o.digest,replace(o,artifacts=tuple(reversed(o.artifacts))).digest)
        for changes in ({"counts":o.counts[1:]},{"counts":tuple(reversed(o.counts))},
                        {"artifacts":o.artifacts[:1]},{"completed_at":day(14)},
                        {"inputs":None}):
            with self.assertRaises(ValueError):
                replace(o,**changes)
        a = o.artifacts[1:]
        with self.assertRaises(ValueError):
            replace(o,artifacts=a,counts=tuple((k,sum(x.kind is k for x in a)) for k in Kind856))

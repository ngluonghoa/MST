from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Reproduction875
from test_synthetic_gates873 import registry873
from test_synthetic_manifest857 import output857
from test_synthetic_temporal809 import day


def reproduction875():
    r = registry873()
    o = output857()
    o = replace(o, inputs=replace(o.inputs, manifest=r.plan.manifest))
    return Reproduction875(r, o, o)


class Reproduction875Tests(unittest.TestCase):
    def test_same_manifest_comparison_not_release(self):
        x = reproduction875()
        self.assertTrue(x.result.identical_artifacts)
        modified = replace(x.repeated, artifacts=(replace(x.repeated.artifacts[0],content=b"changed"),
                                                 x.repeated.artifacts[1]))
        self.assertFalse(replace(x,repeated=modified).result.identical_artifacts)
        with self.assertRaises(ValueError):
            replace(x,original=output857())
        with self.assertRaises(ValueError):
            replace(x,repeated=replace(x.repeated,completed_at=day(22)))

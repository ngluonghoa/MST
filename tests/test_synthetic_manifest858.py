from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import reproduce858
from test_synthetic_manifest857 import output857
from test_synthetic_temporal809 import day


class Reproduction858Tests(unittest.TestCase):
    def test_exact_artifact_reproduction_without_authority(self):
        a = output857()
        b = replace(a,artifacts=tuple(reversed(a.artifacts)),completed_at=day(16))
        r = reproduce858(a,b)
        self.assertTrue(r.identical_artifacts)
        self.assertEqual(r.changed,())
        self.assertNotEqual(r.original_digest,r.repeated_digest)
        self.assertFalse(r.historical_backtest_run)
        self.assertEqual(r.decision,"NO_TRADE")
        changed = replace(a,artifacts=(replace(a.artifacts[0],content=b"changed"),a.artifacts[1]))
        self.assertEqual(reproduce858(a,changed).changed,(("AUDIT","audit"),))
        other = replace(a,inputs=replace(a.inputs,manifest=replace(a.inputs.manifest,
                        versions=replace(a.inputs.manifest.versions,fee="v2"))))
        with self.assertRaises(ValueError):
            reproduce858(a,other)
        with self.assertRaises(ValueError):
            reproduce858(a,None)

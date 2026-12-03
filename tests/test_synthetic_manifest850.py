from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Versions850


def versions850():
    return Versions850(*("v1",)*12,"AS_KNOWN_AT_DECISION")


class Versions850Tests(unittest.TestCase):
    def test_no_implicit_cost_or_revision_policy(self):
        v = versions850()
        self.assertEqual(v.tax,"v1")
        for field in ("detector","parameters","features","calendar","fill","slippage","fee","tax","settlement"):
            with self.assertRaises(ValueError):
                replace(v,**{field:""})
        with self.assertRaises(ValueError):
            replace(v,revision_policy="LATEST")

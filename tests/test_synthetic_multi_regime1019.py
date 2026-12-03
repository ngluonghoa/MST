import unittest
from dataclasses import replace
from test_synthetic_execution659 import T
from swing_trading.synthetic_multi_regime1019 import Protocol1019,Regime1019


def protocol1019():
    return Protocol1019("fixture-exclusive-market-regime-v1","a"*64,T)


class RegimeProtocol1019Tests(unittest.TestCase):
    def test_frozen_definition_and_explicit_synthetic_scope(self):
        p = protocol1019()
        self.assertEqual(len(Regime1019),5)
        for change in ({"revision":""},{"definition_sha256":"a"*63},{"synthetic_only":False}):
            with self.assertRaises(ValueError):
                replace(p,**change)

from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Instrument829


class Instrument829Tests(unittest.TestCase):
    def test_identity_is_stable_and_venue_specific(self):
        a = Instrument829("issuer-1","HOSE")
        self.assertEqual(a,Instrument829("issuer-1","HOSE"))
        self.assertNotEqual(a,Instrument829("issuer-1","HNX"))
        for changes in ({"instrument_id":""},{"venue":" "},{"venue":1}):
            with self.assertRaises(ValueError):
                replace(a,**changes)

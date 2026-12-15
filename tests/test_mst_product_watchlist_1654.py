import unittest
from scripts.mst_product_watchlist1654 import decode_watchlist_values, WATCHLIST_RANGE, WatchlistContractError

def values(rows):
    return {"range": WATCHLIST_RANGE, "majorDimension": "ROWS",
            "values": [["Symbol", "Exchange", "Enabled"], *rows]}

class NativeSheetTests(unittest.TestCase):
    def test_actual_empty_roster_shape(self):
        s = decode_watchlist_values(values([]), revision="drive-1", generation=1)
        self.assertEqual((s.enabled, s.paused), ((), ()))
    def test_native_boolean_and_trailing_blank_rows(self):
        s = decode_watchlist_values(values([["abc", "HOSE", True], [], ["XYZ", "HNX", False]]),
                                    revision="drive-2", generation=2)
        self.assertEqual([x.symbol for x in s.enabled], ["ABC"])
        self.assertEqual([x.symbol for x in s.paused], ["XYZ"])
    def test_partial_or_formula_not_a_valid_member(self):
        for row in (["ABC", "HOSE"], ["=A1", "HOSE", True], ["ABC", "HOSE", 1]):
            with self.assertRaises(WatchlistContractError):
                decode_watchlist_values(values([row]), revision="drive-1", generation=1)

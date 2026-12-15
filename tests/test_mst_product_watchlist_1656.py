import unittest
from dataclasses import replace
from scripts.mst_product_watchlist1654 import decode_watchlist_values, watchlist_delta, WatchlistContractError
from test_mst_product_watchlist_1654 import values
def snapshot(n, rows):
    return decode_watchlist_values(values(rows), revision=f"drive-{n}", generation=n)
class DeltaTests(unittest.TestCase):
    def test_pause_remove_resume_add(self):
        old = snapshot(2, [["AAA","HOSE",True],["BBB","HNX",True],["CCC","HOSE",False]])
        new = snapshot(3, [["AAA","HOSE",False],["CCC","HOSE",True],["DDD","UPCOM",True]])
        p = watchlist_delta(previous=old, current=new, minimum_generation=2)
        self.assertEqual([s.symbol for s in p.to_start], ["CCC","DDD"])
        self.assertEqual([s.symbol for s in p.stopped_by_pause], ["AAA"])
        self.assertEqual([s.symbol for s in p.stopped_by_removal], ["BBB"])
    def test_floor_and_detached_tampering(self):
        x = snapshot(2, [["AAA","HOSE",True]])
        for current, floor in [(x, 3), (replace(x, membership_digest="0"*64), 2)]:
            with self.assertRaises(WatchlistContractError):
                watchlist_delta(previous=None, current=current, minimum_generation=floor)

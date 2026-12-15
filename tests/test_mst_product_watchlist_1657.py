import unittest
from scripts.mst_product_watchlist1654 import plan_watchlist_work, WatchlistContractError
from test_mst_product_watchlist_1656 import snapshot
class WorkTests(unittest.TestCase):
    def test_only_enabled_new_and_continuing(self):
        old = snapshot(1, [["AAA","HOSE",True],["BBB","HNX",True]])
        new = snapshot(2, [["AAA","HOSE",False],["BBB","HNX",True],["CCC","HOSE",True]])
        rows = plan_watchlist_work(previous=old,current=new,minimum_generation=1,provider="SSI",
                  native_timeframes=("D1","M15"),max_native_requests=4,h4_derived_review=True)
        self.assertEqual([(r.security.symbol,r.action) for r in rows], [("CCC","BOOTSTRAP"),("BBB","INCREMENTAL")])
        self.assertTrue(all(r.snapshot_digest == new.snapshot_digest for r in rows))
    def test_budget_and_native_h4_denied_empty_means_no_work(self):
        x = snapshot(1, [])
        args = dict(previous=None,current=x,minimum_generation=1,provider="SSI",
                    native_timeframes=("D1",),max_native_requests=0)
        self.assertEqual(plan_watchlist_work(**args), ())
        with self.assertRaises(WatchlistContractError):
            plan_watchlist_work(**{**args,"native_timeframes":("H4",)})
        with self.assertRaises(WatchlistContractError):
            plan_watchlist_work(**{**args,"current":snapshot(1,[["AAA","HOSE",True]])})

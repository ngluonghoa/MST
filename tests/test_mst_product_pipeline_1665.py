import unittest
from scripts.mst_product_pipeline1664 import InstrumentBinding,bind_watchlist_work,BacktestSourceDenied
from scripts.mst_product_watchlist1654 import plan_watchlist_work
from test_mst_product_watchlist_1656 import snapshot
from test_mst_product_scanner_1658 import NOW
def work():
    return plan_watchlist_work(previous=None,current=snapshot(1,[["AAA","HOSE",True],["BBB","HNX",False]]),
        minimum_generation=1,provider="SSI",native_timeframes=("D1",),max_native_requests=1)
def binding():
    return InstrumentBinding("AAA","HOSE","HOSE:AAA:v1","SSI","master-v1",NOW)
class MasterBindingTests(unittest.TestCase):
    def test_no_paused_security_binding_needed(self):
        result=bind_watchlist_work(work(),(binding(),),cutoff=NOW,master_revision="master-v1")
        self.assertEqual(len(result),1)
        self.assertEqual(result[0][1].instrument_id,"HOSE:AAA:v1")
    def test_no_fallback_or_ambiguous_master(self):
        for rows in ((),(binding(),binding())):
            with self.assertRaises(BacktestSourceDenied):
                bind_watchlist_work(work(),rows,cutoff=NOW,master_revision="master-v1")

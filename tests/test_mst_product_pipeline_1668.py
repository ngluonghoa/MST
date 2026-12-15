import unittest
from dataclasses import replace
from scripts.mst_product_pipeline1664 import analyze_watchlist,InstrumentBinding,BacktestSourceDenied
from test_mst_product_watchlist_1656 import snapshot
from test_mst_product_backtest_1662 import source
from test_unified_mode459 import profile
from test_source_quality import m
def args():
    s=source()
    b=InstrumentBinding("ABC",s.exchange,s.instrument_id,s.provider,"master-v1",m(25))
    return dict(previous=None,current=snapshot(1,[["ABC","HOSE",True],["BBB","HNX",False]]),
        minimum_generation=1,provider=s.provider,native_timeframes=("M15",),max_native_requests=1,
        bindings=(b,),master_revision="master-v1",cutoff=m(30),profile=profile(()))
class WatchlistPipelineTests(unittest.TestCase):
    def test_one_enabled_load_and_real_engine(self):
        calls=[]
        def load(job,b,t):
            calls.append(job.security.symbol);return source()
        r=analyze_watchlist(**args(),load_history=load)
        self.assertEqual(calls,["ABC"])
        self.assertEqual(r[0].status,"PRIVATE_CANDIDATE_REVIEW")
        self.assertFalse(r[0].preview.action_eligible)
    def test_unavailable_or_wrong_scope(self):
        self.assertEqual(analyze_watchlist(**args(),load_history=lambda *_:None)[0].status,"HOLD_SOURCE_UNAVAILABLE")
        with self.assertRaises(BacktestSourceDenied):
            analyze_watchlist(**args(),load_history=lambda *_:replace(source(),provider="OTHER",rows=()))

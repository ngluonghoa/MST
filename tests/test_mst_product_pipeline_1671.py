import unittest
from dataclasses import replace
from scripts.mst_product_pipeline1664 import run_source_scanner,InstrumentBinding
from swing_trading.market_data import Timeframe
from decimal import Decimal
from test_mst_product_backtest_1662 import source
from test_mst_product_scanner_1658 import scan,NOW
from test_mst_product_watchlist_1656 import snapshot
def d1(symbol):
    s=source();row=s.rows[0]
    k=replace(row.market_bar_key,timeframe=Timeframe.D1,instrument_id="HOSE:"+symbol+":v1")
    obs=replace(row.observation_key,market_bar_key=k,provider_id="SSI")
    rev=replace(row.observation_revision,observation_key=obs)
    row=replace(row,market_bar_key=k,observation_key=obs,observation_revision=rev)
    return replace(s,provider="SSI",instrument_id=k.instrument_id,keys=(k,),rows=(row,))
class SourceScannerTests(unittest.TestCase):
    def test_d1_then_shortlisted_only_and_abstain_on_missing_frames(self):
        x=scan(candidate_limit=1)
        bindings=(InstrumentBinding("AAA","HOSE","HOSE:AAA:v1","SSI","master-v1",NOW),
                  InstrumentBinding("BBB","HNX","HNX:BBB:v1","SSI","master-v1",NOW))
        calls=[]
        def load_d1(b,t):
            calls.append(("D1",b.symbol));return d1("AAA") if b.symbol=="AAA" else None
        def load_deep(b,t,frames):
            calls.append(("DEEP",b.symbol));return d1("AAA")
        r=run_source_scanner(x,bindings=bindings,load_d1=load_d1,load_deep=load_deep,
             reviewed_rank=lambda row,p:("REVIEW_CANDIDATE",Decimal("1")),max_frame_requests=6,
             watchlist=snapshot(1,[]))
        self.assertEqual(calls,[("D1","BBB"),("D1","AAA"),("DEEP","AAA")])
        self.assertEqual(r["candidates"][0]["review_status"],"ABSTAIN")
        self.assertEqual(r["watchlist_writes"],0)

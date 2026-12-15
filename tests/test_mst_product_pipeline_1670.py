import unittest
from dataclasses import replace
from scripts.mst_product_pipeline1664 import scoped_frame_reviews,InstrumentBinding,BacktestSourceDenied
from test_mst_product_backtest_1662 import source
from test_source_quality import m
class FrameEvidenceTests(unittest.TestCase):
    def test_actual_frame_evidence_and_no_missing_fill(self):
        s=source();b=InstrumentBinding("ABC",s.exchange,s.instrument_id,s.provider,"master-v1",m(25))
        self.assertEqual(scoped_frame_reviews(s,b,cutoff=m(20)),())
        r=scoped_frame_reviews(s,b,cutoff=m(30))
        self.assertEqual([x.timeframe for x in r],["M15"])
        self.assertEqual(len(r[0].evidence_digest),64)
        self.assertEqual(r[0].known_at,m(25))
        with self.assertRaises(BacktestSourceDenied):
            scoped_frame_reviews(s,replace(b,instrument_id="OTHER"),cutoff=m(30))

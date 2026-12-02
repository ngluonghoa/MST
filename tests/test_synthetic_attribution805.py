import unittest
from swing_trading.synthetic_attribution799 import allocations801,concentration_peaks805
from test_synthetic_roundtrip781 import marks781


class Concentration805Tests(unittest.TestCase):
    def test_maximum_and_first_tied_ordinal_per_instrument(self):
        e = marks781()
        rows = allocations801(e)
        peaks = concentration_peaks805(e)
        keys = {(i,v) for r in rows for i,v,w in r.instruments}
        self.assertEqual({(p.instrument_id,p.venue) for p in peaks},keys)
        for p in peaks:
            vals = [(r.ordinal,w) for r in rows for i,v,w in r.instruments
                    if (i,v)==(p.instrument_id,p.venue)]
            self.assertEqual(p.weight,max(w for _,w in vals))
            self.assertEqual(p.ordinal,min(i for i,w in vals if w==p.weight))

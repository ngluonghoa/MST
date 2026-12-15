import unittest
from scripts.mst_product_pipeline1664 import read_complete_watchlist, WatchlistContractError
from test_mst_product_watchlist_1655 import Session,metadata,SHEET,PARENT
from test_mst_product_watchlist_1654 import values
def grid(rows=1200,cols=3):
    return {"spreadsheetId":SHEET,"sheets":[{"properties":{"title":"Watchlist","sheetType":"GRID","gridProperties":{"rowCount":rows,"columnCount":cols}}}]}
def run(s):
    return read_complete_watchlist(s,sheet_id=SHEET,parent_id=PARENT,confirm="READ_WATCHLIST_ONLY")
class CompleteGridTests(unittest.TestCase):
    def test_complete_grid_and_empty_roster(self):
        s=Session([metadata(),grid(),metadata(),values([]),metadata(),grid(),metadata()])
        self.assertEqual(run(s).enabled,())
        self.assertEqual(len(s.calls),7)
    def test_expanded_grid_and_midread_revision_denied(self):
        for replies in ([metadata(),grid(1201)], [metadata(),grid(),metadata(),values([]),metadata(),grid(),metadata("8")]):
            with self.assertRaises(WatchlistContractError): run(Session(replies))

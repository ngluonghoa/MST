import unittest
from scripts.mst_product_watchlist1654 import read_private_watchlist, WatchlistContractError
from test_mst_product_watchlist_1654 import values

SHEET, PARENT = "sheet_test_id", "parent_test_id"
class Reply:
    status_code = 200
    def __init__(self, obj): self.obj = obj
    def json(self): return self.obj
class Session:
    def __init__(self, responses): self.responses = iter(responses); self.calls = []
    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return Reply(next(self.responses))
def metadata(version="7", **changes):
    return {"id": SHEET, "parents": [PARENT], "mimeType": "application/vnd.google-apps.spreadsheet",
            "trashed": False, "shared": False, "ownedByMe": True, "isAppAuthorized": True,
            "version": version, **changes}
def read(s):
    return read_private_watchlist(s, sheet_id=SHEET, parent_id=PARENT, confirm="READ_WATCHLIST_ONLY")
class PrivateReadTests(unittest.TestCase):
    def test_read_fenced_version_and_literal_values(self):
        s = Session([metadata(), values([["ABC", "HOSE", True]]), metadata()])
        self.assertEqual(read(s).generation, 7)
        self.assertEqual(len(s.calls), 3)
        self.assertEqual(s.calls[1][1]["params"]["valueRenderOption"], "FORMULA")
        self.assertTrue(all(not args["allow_redirects"] for _, args in s.calls))
    def test_torn_read_or_nonprivate_denied(self):
        for replies in ([metadata(), values([]), metadata("8")], [metadata(shared=True)]):
            with self.assertRaises(WatchlistContractError):
                read(Session(replies))

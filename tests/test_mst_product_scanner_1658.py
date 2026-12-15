import unittest
from datetime import datetime, timezone, timedelta
from scripts.mst_product_scanner1658 import prepare_manual_scan, ScannerContractError
NOW = datetime(2026,12,15,4,tzinfo=timezone.utc)
def listing(s="AAA",v="HOSE",**changes):
    return {"venue":v,"symbol":s,"first_listed":"2024-01-01","delisted":None,"suspended":False,**changes}
def scan(**changes):
    args = dict(trigger="manual",source_revision="master-v1",as_of=NOW,master_known_at=NOW,
                exchanges=("HOSE","HNX"),listings=[listing(),listing("BBB","HNX"),listing("CCC","HOSE",suspended=True)],
                provider="SSI",policy_id="reviewed-policy-v1",max_d1_requests=2,candidate_limit=2)
    return prepare_manual_scan(**{**args,**changes})
class ManualScanTests(unittest.TestCase):
    def test_pit_universe_and_snapshot_order(self):
        x=scan()
        self.assertEqual([s.symbol for s in x.universe.eligible],["BBB","AAA"])
        self.assertEqual(x.scan_id,scan(listings=list(reversed([listing(),listing("BBB","HNX"),listing("CCC","HOSE",suspended=True)]))).scan_id)
        self.assertNotEqual(x.scan_id,scan(policy_id="reviewed-policy-v2").scan_id)
    def test_schedule_future_master_and_budget_fail_closed(self):
        for change in ({"trigger":"cron"},{"master_known_at":NOW+timedelta(seconds=1)},{"max_d1_requests":1}):
            with self.assertRaises(ScannerContractError): scan(**change)

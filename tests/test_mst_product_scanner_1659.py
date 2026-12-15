import unittest
from dataclasses import replace
from decimal import Decimal
from scripts.mst_product_scanner1658 import run_d1_discovery, BroadFinding, ScannerContractError
from test_mst_product_scanner_1658 import scan, NOW
def finding(security,provider="SSI",policy="reviewed-policy-v1",score="2"):
    return BroadFinding(security,provider,policy,NOW,"REVIEW_CANDIDATE","a"*64,Decimal(score))
class DiscoveryTests(unittest.TestCase):
    def test_one_call_per_member_and_missing_explicit(self):
        x=scan();calls=[]
        def evaluate(s,t,p,q):
            calls.append(s)
            return finding(s,p,q) if s.symbol=="AAA" else None
        result=run_d1_discovery(x,evaluate)
        self.assertEqual(tuple(calls),x.universe.eligible)
        self.assertEqual([r.security.symbol for r in result.findings],["AAA"])
        self.assertEqual([r.symbol for r in result.unavailable],["BBB"])
    def test_foreign_provider_and_unrankable_candidate_denied(self):
        x=scan()
        for bad in (lambda s: finding(s,"OTHER"),lambda s: replace(finding(s),rank_value=None)):
            with self.assertRaises(ScannerContractError): run_d1_discovery(x,lambda s,*_:bad(s))

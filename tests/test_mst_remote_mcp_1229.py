import unittest
import json
from scripts.mst_remote_mcp_dnse1229 import *

def report():
    flags = dict.fromkeys(("authenticated","live_market_data_read","retention_authorized",
                           "cache_publication_authorized","trading_authorized"), False)
    caps = dict.fromkeys(("authorization_code","dynamic_registration","pkce_s256",
                          "public_client","refresh_token"), True)
    return {"schema":"mst.remote_mcp.discovery.v1","providers":[
        dict(flags,provider="SSI",status="HOLD",reason="METADATA_HTTP_DENIED"),
        dict(flags,provider="DNSE",status="METADATA_ONLY_UNVERIFIED",advertised=caps),
        dict(flags,provider="VCBS",status="METADATA_ONLY_UNVERIFIED",
             advertised=dict(caps,refresh_token=False))]}

def observation():
    return dnse_observation(DISCOVERY_RUN,DISCOVERY_JOB,DISCOVERY_CHECKOUT,
                            json.dumps(report()).encode())

class ObservationTests(unittest.TestCase):
    def test_observed_flags_not_authority(self):
        o=observation()
        self.assertTrue(o.capabilities.refresh_token)
        self.assertFalse(o.authenticated)
        self.assertFalse(o.trading_authorized)
    def test_reject_drift_and_grant(self):
        for key, value in (("authenticated",True),("status","HOLD"),
                           ("advertised",{"refresh_token":True})):
            obj=report()
            obj["providers"][1][key]=value
            with self.assertRaises(QualificationDenied):
                dnse_observation(DISCOVERY_RUN,DISCOVERY_JOB,DISCOVERY_CHECKOUT,json.dumps(obj).encode())
        with self.assertRaises(QualificationDenied):
            dnse_observation(DISCOVERY_RUN+1,DISCOVERY_JOB,DISCOVERY_CHECKOUT,json.dumps(report()).encode())

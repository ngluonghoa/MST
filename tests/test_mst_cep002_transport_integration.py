"""Transport retry must preserve hosted evidence identity and live read accounting."""
from http.client import RemoteDisconnected
import unittest
from unittest.mock import patch
from scripts.mst_cep002_hosted import BulkCommitRead, full_audit
from scripts.mst_cep002_transport import retry_get

A, B = 'a'*40, 'b'*40


def row(sha):
    return {'sha':sha,'parents':[],'commit':{'tree':{'sha':A},'message':'exact'}}


class RetryIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.waits = []
        p = patch('scripts.mst_cep002_hosted.retry_get', side_effect=lambda g,p:retry_get(g,p,sleep=self.waits.append))
        p.start(); self.addCleanup(p.stop)

    def test_live_attempt_accounting_and_no_mutable_cache(self):
        calls = []
        def get(path):
            calls.append(path)
            if len(calls) in (1,4):
                raise RemoteDisconnected('transient')
            return {'revision':len(calls)}
        reader = BulkCommitRead(get)
        self.assertEqual(reader('/branches/main'),{'revision':2})
        self.assertEqual(reader('/branches/main'),{'revision':3})
        self.assertEqual(reader('/branches/main'),{'revision':5})
        self.assertEqual((reader.calls,reader.hits),(5,0))
        self.assertEqual(self.waits,[.25,.25])

    def test_exhausted_bulk_read_does_not_publish_partial_cache(self):
        def get(path):
            if path == '/pulls/1':
                return {'merged':True,'commits':2,'head':{'sha':B}}
            raise RemoteDisconnected('closed')
        reader = BulkCommitRead(get)
        with self.assertRaises(RemoteDisconnected):
            reader('/pulls/1')
        self.assertEqual((reader.calls,reader.hits,reader.commits),(4,0,{}))
        self.assertEqual(self.waits,[.25,.5])

    def test_retry_does_not_relax_immutable_identity(self):
        calls=[]
        def get(path):
            calls.append(path)
            if len(calls)==1:
                raise RemoteDisconnected('closed')
            return row(B)
        reader=BulkCommitRead(get)
        with self.assertRaisesRegex(ValueError,'HOSTED_COMMIT_IDENTITY'):
            reader('/commits/'+A)
        self.assertEqual((reader.calls,reader.hits,reader.commits),(2,0,{}))

    def test_successful_audit_counts_retries_and_still_rejects_drift(self):
        for drift in (False,True):
            calls=[]
            def get(path):
                calls.append(path)
                if len(calls)==1:
                    raise RemoteDisconnected('closed')
                return {'commit':{'sha':B if drift and len(calls)==3 else A}}
            args=(get,214,lambda g,i:({'native_activation':{}},[],{}),lambda g,s,r:{'main_sha':A,'bcg':'PASS'},lambda x:x)
            if drift:
                with self.assertRaisesRegex(ValueError,'HOSTED_MAIN_CHANGED'):
                    full_audit(*args)
            else:
                report=full_audit(*args)
                self.assertEqual(report['api_requests'],3)
                self.assertFalse(report['acceptance_authority'])

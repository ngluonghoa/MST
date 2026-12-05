"""No retry of verification errors and no fallback to stale evidence."""
import json
from http.client import IncompleteRead, RemoteDisconnected
import unittest
from scripts.mst_cep002_transport import retry_get


class TransportTests(unittest.TestCase):
    def test_transient_then_fresh_success(self):
        calls, waits = [], []
        def get(path):
            calls.append(path)
            if len(calls) == 1:
                raise RemoteDisconnected('remote closed')
            if len(calls) == 2:
                raise IncompleteRead(b'partial')
            return {'revision': len(calls)}
        self.assertEqual(retry_get(get,'/branches/main',sleep=waits.append),{'revision':3})
        self.assertEqual(calls,['/branches/main']*3)
        self.assertEqual(waits,[0.25,0.5])

    def test_exhaustion_preserves_failure(self):
        for exc in (RemoteDisconnected('closed'), ConnectionResetError('reset'), TimeoutError('timeout')):
            calls, waits = [], []
            def get(path):
                calls.append(path)
                raise exc
            with self.subTest(exc=exc), self.assertRaises(type(exc)) as caught:
                retry_get(get,'/issues/214',sleep=waits.append)
            self.assertIs(caught.exception,exc)
            self.assertEqual(len(calls),3)
            self.assertEqual(waits,[0.25,0.5])

    def test_no_retry_of_semantic_or_http_errors(self):
        for exc in (ValueError('CEP002_GITHUB_HTTP_403'), json.JSONDecodeError('bad','',0),
                    KeyError('sha'), OSError('unclassified'), TypeError('bad')):
            calls, waits = [], []
            def get(path):
                calls.append(path)
                raise exc
            with self.subTest(exc=exc), self.assertRaises(type(exc)):
                retry_get(get,'/branches/main',sleep=waits.append)
            self.assertEqual(len(calls),1)
            self.assertEqual(waits,[])

    def test_success_without_retry(self):
        waits = []
        value = {'fresh': True}
        self.assertIs(retry_get(lambda path:value,'/branches/main',sleep=waits.append),value)
        self.assertEqual(waits,[])

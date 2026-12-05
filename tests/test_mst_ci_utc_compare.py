"""Byte comparator rejects changed content even if receipt hashes are recomputed."""
import base64
import copy
import hashlib
import unittest
from scripts.mst_ci_utc_compare import canonical, compare


class UTCCompareTests(unittest.TestCase):
    def pair(self):
        data=b'synthetic'
        p={'independent_rebuild':True,'typed_rejection':'MST_1128_TYPED_DETAILED_OUTPUT','artifacts':[['AUDIT','a',hashlib.sha256(data).hexdigest(),base64.b64encode(data).decode()]]}
        r={'mode':'baseline','sha':'a','python':'3.12','acceptance_authority':False,'proof':p,'proof_sha256':hashlib.sha256(canonical(p)).hexdigest(),'build_seconds':2,'rebuild_seconds':3}
        return r,dict(copy.deepcopy(r),mode='candidate',sha='b')

    def test_exact_match(self):
        a,b=self.pair()
        self.assertTrue(compare(a,b,'a','b','3.12')['exact_bytes_equal'])

    def test_rehashed_changed_bytes(self):
        a,b=self.pair();row=b['proof']['artifacts'][0];row[2]=hashlib.sha256(b'other').hexdigest();row[3]=base64.b64encode(b'other').decode();b['proof_sha256']=hashlib.sha256(canonical(b['proof'])).hexdigest()
        with self.assertRaisesRegex(ValueError,'EXACT_OUTPUT_BYTES_DRIFT'):
            compare(a,b,'a','b','3.12')

    def test_wrong_identity_or_hash(self):
        a,b=self.pair();b['sha']='c'
        with self.assertRaisesRegex(ValueError,'PAIR_IDENTITY'):
            compare(a,b,'a','b','3.12')
        a,b=self.pair();b['proof_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'PROOF_HASH'):
            compare(a,b,'a','b','3.12')

import unittest
from dataclasses import replace
from datetime import timedelta
from hashlib import sha256
from test_synthetic_source_archive1141 import plan_fixture1141
from test_synthetic_manifest854 import manifest854
from swing_trading.synthetic_source_archive1139 import fixture_bytes1145,SourceArchive1145
from swing_trading.synthetic_manifest849 import Input855
from swing_trading.synthetic_temporal809 import TemporalPlan810,Window809,Fold809
from swing_trading.synthetic_universe829 import Instrument829


def source_archive_fixture1145():
    p = plan_fixture1141()
    before = p.start-timedelta(days=2)
    split = TemporalPlan810(Window809(Fold809.DEVELOPMENT,before,p.start-timedelta(days=1)),
                            Window809(Fold809.VALIDATION,p.start-timedelta(days=1),p.start),
                            Window809(Fold809.HOLDOUT,p.start,p.stop),0,before)
    data = fixture_bytes1145(p)
    m = manifest854()
    m = replace(m,run=replace(m.run,created_at=before),
                dataset=replace(m.dataset,provider_id="MST_SYNTHETIC_SOURCE_FAULTS",
                                coverage_start=before,coverage_stop=p.stop,dataset_digest=sha256(data).hexdigest()),
                study=replace(m.study,start=before,stop=p.stop,universe=(Instrument829("MSTFIXTURE","HOSE"),),exclusions=()),
                protocol=replace(m.protocol,split=split))
    return SourceArchive1145(p,Input855(m,data))


class Manifest1145Tests(unittest.TestCase):
    def test_exact_plan_bytes(self):
        a = source_archive_fixture1145()
        self.assertEqual(a.inputs.dataset_bytes,fixture_bytes1145(a.plan))
        with self.assertRaisesRegex(ValueError,"EXACT_FIXTURE_BYTES"):
            replace(a,plan=replace(a.plan,attempts=a.plan.attempts[:-1]))

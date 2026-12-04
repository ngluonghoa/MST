import unittest
from dataclasses import replace
from datetime import timedelta
from hashlib import sha256
from test_synthetic_manifest854 import manifest854
from test_synthetic_detector_archive1131 import event_fixture1131, lifecycle_fixture1131
from swing_trading.synthetic_detector_archive1129 import DetectorArchive1132, fixture_bytes1131, scope1132
from swing_trading.detector_event_validation639 import EventCohort642
from swing_trading.synthetic_manifest849 import Input855
from swing_trading.synthetic_temporal809 import TemporalPlan810, Window809, Fold809
from swing_trading.synthetic_universe829 import Instrument829


def archive_fixture1132(f=None):
    f = f or event_fixture1131()
    s = f.study
    frozen = s.protocol.frozen_utc if isinstance(s,EventCohort642) else s.plan.frozen_utc
    stop = (s.as_of if isinstance(s,EventCohort642) else s.plan.as_of)+timedelta(days=1)
    before = frozen-timedelta(days=2)
    split = TemporalPlan810(Window809(Fold809.DEVELOPMENT,before,frozen-timedelta(days=1)),
                            Window809(Fold809.VALIDATION,frozen-timedelta(days=1),frozen),
                            Window809(Fold809.HOLDOUT,frozen,stop),0,before)
    k = scope1132(f)
    data = fixture_bytes1131(f)
    m = manifest854()
    horizon = s.protocol.horizon_seconds if isinstance(s,EventCohort642) else s.plan.horizon_seconds
    label = s.protocol.protocol_id if isinstance(s,EventCohort642) else "phase-horizon"
    variant = f"{k.variant.zone_id}/{k.variant.strategy.value}/{k.variant.variant_id}"
    m = replace(m,run=replace(m.run,created_at=before,code_sha=f.code_sha),
                versions=replace(m.versions,parameters=f.profile_sha,variant=variant,label=label),
                dataset=replace(m.dataset,coverage_start=before,coverage_stop=stop,dataset_digest=sha256(data).hexdigest()),
                study=replace(m.study,start=before,stop=stop,universe=(Instrument829(k.instrument_id,k.exchange),),exclusions=()),
                protocol=replace(m.protocol,split=split,label_horizon_seconds=horizon))
    return DetectorArchive1132(f,Input855(m,data))


class Binding1132Tests(unittest.TestCase):
    def test_reject_unrelated_fixture(self):
        a = archive_fixture1132()
        self.assertEqual(a.inputs.dataset_bytes,fixture_bytes1131(a.fixture))
        with self.assertRaisesRegex(ValueError,"EXACT_FIXTURE_BYTES"):
            replace(a,fixture=lifecycle_fixture1131())

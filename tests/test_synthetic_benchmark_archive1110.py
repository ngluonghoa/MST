import unittest
from dataclasses import replace
from datetime import timedelta
from functools import lru_cache
from hashlib import sha256
from test_synthetic_benchmark_bundle1099 import input1099
from test_synthetic_manifest854 import manifest854
from swing_trading.synthetic_benchmark_archive1109 import ArchiveInput1110, fixture_bytes1109
from swing_trading.synthetic_manifest849 import Input855
from swing_trading.synthetic_temporal809 import Window809, Fold809, TemporalPlan810
from swing_trading.synthetic_universe829 import Instrument829


@lru_cache(maxsize=1)
def archive1110():
    i = input1099()
    start = i.study.primary.cycles[0].plan.buys.plan.config.frozen_utc
    stop = i.study.primary.cycles[-1].plan.cutoff+timedelta(days=3)
    before = start-timedelta(days=3)
    split = TemporalPlan810(Window809(Fold809.DEVELOPMENT,before,start-timedelta(days=2)),
                            Window809(Fold809.VALIDATION,start-timedelta(days=2),start),
                            Window809(Fold809.HOLDOUT,start,stop),0,before)
    universe = tuple(sorted({Instrument829(p.instrument,p.evidence.session.venue)
        for c in i.study.primary.cycles for b in c.plan.books
        for p in b.replay.plan.buys.budget.replay.study.orders.calendar.pools}))
    data = fixture_bytes1109(i)
    m = manifest854()
    m = replace(m,run=replace(m.run,created_at=before),
        dataset=replace(m.dataset,coverage_start=before,coverage_stop=stop,dataset_digest=sha256(data).hexdigest()),
        study=replace(m.study,start=before,stop=stop,universe=universe,exclusions=()),
        protocol=replace(m.protocol,split=split,seed=i.policy.seed,benchmarks=(i.study.benchmark.baseline_id,)))
    return ArchiveInput1110(i,Input855(m,data))


class ManifestBinding1110Tests(unittest.TestCase):
    def test_exact_input_not_an_unrelated_valid_manifest(self):
        a = archive1110()
        self.assertEqual(a.manifest_input.dataset_bytes,fixture_bytes1109(a.review))
        other = b"unrelated"
        m = a.manifest_input.manifest
        foreign = Input855(replace(m,dataset=replace(m.dataset,dataset_digest=sha256(other).hexdigest())),other)
        with self.assertRaisesRegex(ValueError,"EXACT_SYNTHETIC_FIXTURE_BINDING"):
            replace(a,manifest_input=foreign)
        with self.assertRaisesRegex(ValueError,"EXACT_MANIFEST_INPUT"):
            replace(a,manifest_input=None)

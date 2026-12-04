import unittest
from dataclasses import replace
from hashlib import sha256
from test_synthetic_ablation843 import ablation843
from test_synthetic_manifest854 import manifest854
from swing_trading.synthetic_experiment709 import BootstrapPolicy716
from swing_trading.synthetic_ablation839 import Mode840
from swing_trading.synthetic_manifest849 import Input855
from swing_trading.synthetic_ablation_archive1149 import AblationArchive1155,fixture_bytes1155


def archive_fixture1155():
    a = ablation843()
    policy = BootstrapPolicy716(17,200,True)
    data = fixture_bytes1155(a,policy)
    m = manifest854()
    m = replace(m,dataset=replace(m.dataset,provider_id="MST_SYNTHETIC_ABC",dataset_digest=sha256(data).hexdigest()),
                study=replace(m.study,universe=(a.workload.cases[0].instrument,),exclusions=()),
                versions=replace(m.versions,label=a.workload.label_policy),
                protocol=replace(m.protocol,benchmarks=tuple(sorted(k.value for k in Mode840)),
                                 seed=policy.seed,label_horizon_seconds=3*86400,
                                 limitations=tuple(sorted(("cost-policy:"+a.workload.cost_policy,
                                                           "source-policy:"+a.workload.source_policy)))))
    return AblationArchive1155(a,policy,Input855(m,data))


class Archive1155Tests(unittest.TestCase):
    def test_exact_canonical_fixture_seed_binding(self):
        a = archive_fixture1155()
        self.assertEqual(a.inputs.dataset_bytes,fixture_bytes1155(a.ablation,a.policy))
        with self.assertRaisesRegex(ValueError,"EXACT_FIXTURE_BYTES"):
            replace(a,policy=replace(a.policy,seed=18))

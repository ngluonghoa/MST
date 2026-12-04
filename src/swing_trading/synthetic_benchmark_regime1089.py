"""Synthetic matched benchmark entry-regime comparison; no market classification authority."""
from dataclasses import dataclass

from .synthetic_chain_benchmark1049 import Study1050, matched1052
from .synthetic_chain_regime1039 import ChainRegime1039


@dataclass(frozen=True)
class PairedRegime1089:
    study: Study1050
    primary: ChainRegime1039
    reference: ChainRegime1039

    def __post_init__(self) -> None:
        matched1052(self.study)
        if type(self.primary) is not ChainRegime1039 or type(self.reference) is not ChainRegime1039:
            raise ValueError("MST_1089_EXACT_REGIME_STUDIES")
        if self.primary.chain!=self.study.primary or self.reference.chain!=self.study.reference:
            raise ValueError("MST_1089_EXACT_ARM_BINDING")
        self.primary.__post_init__()
        if self.primary is not self.reference:
            self.reference.__post_init__()
        for a,b in zip(self.primary.studies,self.reference.studies):
            if a.protocol!=b.protocol or a.observations!=b.observations:
                raise ValueError("MST_1089_IDENTICAL_FROZEN_REGIME_EVIDENCE")


from .synthetic_chain_regime1039 import Report1048, report1048
from .synthetic_multi_regime1019 import Regime1019


@dataclass(frozen=True)
class Reports1090:
    primary: Report1048
    reference: Report1048


def reports1090(pair: PairedRegime1089) -> Reports1090:
    if type(pair) is not PairedRegime1089:
        raise ValueError("MST_1090_EXACT_PAIR")
    pair.__post_init__()
    a = report1048(pair.primary)
    b = a if pair.primary is pair.reference else report1048(pair.reference)
    if a.evidence!=b.evidence:
        raise ValueError("MST_1090_EXACT_COMMON_OBSERVATIONS")
    for r in (a,b):
        expected = tuple(Regime1019)
        if tuple(x.coverage.regime for x in r.support)!=expected:
            raise ValueError("MST_1090_EXACT_SUPPORT_LABELS")
        if tuple(x.regime for x in r.outcomes)!=expected or tuple(x.regime for x in r.holding)!=expected:
            raise ValueError("MST_1090_EXACT_METRIC_LABELS")
    return Reports1090(a,b)

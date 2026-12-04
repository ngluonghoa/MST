"""Integrated synthetic benchmark evidence, never trade or market authority."""
from dataclasses import dataclass

from .synthetic_chain_benchmark1049 import Study1050, matched1052
from .synthetic_benchmark_marks1059 import PairedMarks1059, evidence1061
from .synthetic_benchmark_regime1089 import PairedRegime1089
from .synthetic_experiment709 import BootstrapPolicy716


@dataclass(frozen=True)
class ReviewInput1099:
    study: Study1050
    marks: PairedMarks1059
    regimes: PairedRegime1089
    policy: BootstrapPolicy716

    def __post_init__(self) -> None:
        matched1052(self.study)
        if type(self.regimes) is not PairedRegime1089 or self.regimes.study != self.study:
            raise ValueError("MST_1099_EXACT_REGIME_BINDING")
        self.regimes.__post_init__()
        evidence1061(self.marks)
        if len(self.marks.primary) != len(self.study.primary.cycles):
            raise ValueError("MST_1099_EXACT_MARK_INVENTORY")
        if type(self.policy) is not BootstrapPolicy716:
            raise ValueError("MST_1099_EXACT_BOOTSTRAP_POLICY")
        self.policy.__post_init__()

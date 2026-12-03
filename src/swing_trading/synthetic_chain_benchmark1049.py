"""Matched synthetic settled-chain benchmark comparisons; no market authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import _id849, _hex849, _digest849
from .synthetic_multi_cycles1029 import Chain1032, Closed1029
from .synthetic_shared_sessions889 import Calendar889
from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class Benchmark1049:
    baseline_id: str
    definition_sha256: str
    frozen_utc: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not _id849(self.baseline_id) or not _hex849(self.definition_sha256, 64):
            raise ValueError("MST_1049_EXACT_BASELINE_DEFINITION")
        if self.synthetic_only is not True:
            raise ValueError("MST_1049_SYNTHETIC_ONLY")


@dataclass(frozen=True)
class Study1050:
    primary: Chain1032
    reference: Chain1032
    benchmark: Benchmark1049

    def __post_init__(self) -> None:
        if type(self.primary) is not Chain1032 or type(self.reference) is not Chain1032:
            raise ValueError("MST_1050_EXACT_CHAINS")
        self.primary.__post_init__()
        if self.reference is not self.primary:
            self.reference.__post_init__()
        if type(self.benchmark) is not Benchmark1049:
            raise ValueError("MST_1050_EXACT_BENCHMARK")
        self.benchmark.__post_init__()
        if len(self.primary.cycles) != len(self.reference.cycles):
            raise ValueError("MST_1050_MATCHED_CYCLE_COUNT")
        if self.primary.initial_cash != self.reference.initial_cash:
            raise ValueError("MST_1050_MATCHED_INITIAL_CAPITAL")
        starts = (self.primary.cycles[0].plan.buys.plan.config.frozen_utc,
                  self.reference.cycles[0].plan.buys.plan.config.frozen_utc)
        if self.benchmark.frozen_utc > min(starts):
            raise ValueError("MST_1050_PRE_STUDY_FREEZE")

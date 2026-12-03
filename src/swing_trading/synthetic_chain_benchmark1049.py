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

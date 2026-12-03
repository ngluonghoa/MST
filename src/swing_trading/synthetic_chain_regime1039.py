"""Synthetic settled-cycle entry-regime attribution; no market or trade authority."""
from dataclasses import dataclass, asdict
from fractions import Fraction

from .synthetic_multi_cycles1029 import Chain1032, cash1033, outcomes1034, rates1036
from .synthetic_multi_regime1019 import (Study1021, Observation1020, Regime1019, TaggedLot1023,
    Cohort1024, Coverage1025, Outcome1026, tagged1023, cohorts1024, _coverage1025, _outcome1026)
from .synthetic_constrained_metrics939 import _closed940, _holding943
from .synthetic_portfolio_metrics699 import HoldingDuration704
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class ChainRegime1039:
    chain: Chain1032
    studies: tuple[Study1021, ...]

    def __post_init__(self) -> None:
        if type(self.chain) is not Chain1032:
            raise ValueError("MST_1039_EXACT_CHAIN")
        self.chain.__post_init__()
        if type(self.studies) is not tuple or len(self.studies) != len(self.chain.cycles):
            raise ValueError("MST_1039_EXACT_STUDY_INVENTORY")
        for cycle, study in zip(self.chain.cycles, self.studies):
            if type(study) is not Study1021 or study.plan != cycle.plan:
                raise ValueError("MST_1039_EXACT_CYCLE_BINDING")
            study.__post_init__()
            if study.protocol != self.studies[0].protocol:
                raise ValueError("MST_1039_COMMON_FROZEN_PROTOCOL")

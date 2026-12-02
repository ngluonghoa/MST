"""§649–658 synthetic detector phase lifecycle diagnostics, never live phase promotion."""
from dataclasses import dataclass
from datetime import datetime,timedelta
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
import re
from typing import Callable,cast

from .candidate_inventory589 import VariantKey589
from .cross_zone_validation630 import CrossZoneSequence630
from .detector_event_validation639 import EventScope639,CoverageWindow641,coverage641
from .market_data import MarketBarKey
from .replay import require_utc
from .source_quality import CanonicalCandleV12
from .unified_mode459 import _typed
from .zone_manifest_v03 import PHASES


def _identifier649(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=128


@dataclass(frozen=True)
class PhaseSetup649:
    scope: EventScope639
    setup_id: str
    origin_key: MarketBarKey

    def __post_init__(self) -> None:
        if type(self.scope) is not EventScope639 or type(self.origin_key) is not MarketBarKey:
            raise ValueError("MST_649_EXACT_SETUP_KEY")
        if not _identifier649(self.setup_id) or (self.origin_key.instrument_id,self.origin_key.exchange)!=(self.scope.instrument_id,self.scope.exchange):
            raise ValueError("MST_649_EXACT_SETUP_SCOPE")


class SyntheticPhase649(str,Enum):
    CANDIDATE="CANDIDATE"
    EARLY="EARLY"
    CONFIRMED="CONFIRMED"


def _evidence649(setup: PhaseSetup649, event_id: str, observed: datetime, bar: CanonicalCandleV12) -> None:
    require_utc(observed)
    if type(setup) is not PhaseSetup649 or not _identifier649(event_id) or type(bar) is not CanonicalCandleV12:
        raise ValueError("MST_649_EXACT_EVENT_EVIDENCE")
    k=bar.market_bar_key
    if (k.instrument_id,k.exchange)!=(setup.scope.instrument_id,setup.scope.exchange):
        raise ValueError("MST_649_EVENT_SCOPE")
    if k.bar_start_utc<setup.origin_key.bar_start_utc or not bar.source_event_ids or not bar.confirmation_prerequisites(observed):
        raise ValueError("MST_649_EVENT_NOT_CAUSALLY_VERIFIED")


@dataclass(frozen=True)
class PhaseObservation649:
    setup: PhaseSetup649
    event_id: str
    phase: SyntheticPhase649
    observed_utc: datetime
    private_bar: CanonicalCandleV12
    synthetic_only: bool=True

    def __post_init__(self) -> None:
        if type(self.phase) is not SyntheticPhase649 or self.synthetic_only is not True:
            raise ValueError("MST_649_SYNTHETIC_PHASE_ONLY")
        _evidence649(self.setup,self.event_id,self.observed_utc,self.private_bar)

    @property
    def first_actionable_utc(self) -> None:
        return None


@dataclass(frozen=True)
class PhaseInvalidation650:
    setup: PhaseSetup649
    event_id: str
    observed_utc: datetime
    private_bar: CanonicalCandleV12
    reason: str
    synthetic_only: bool=True

    def __post_init__(self) -> None:
        if self.synthetic_only is not True or not _identifier649(self.reason):
            raise ValueError("MST_650_EXPLICIT_SYNTHETIC_INVALIDATION")
        _evidence649(self.setup,self.event_id,self.observed_utc,self.private_bar)

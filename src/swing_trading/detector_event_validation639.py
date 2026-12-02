"""§639–648 synthetic L1 event diagnostics; not approved detector or trading performance."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from typing import Callable, cast

from .candidate_events591 import TriggerWitness593
from .candidate_inventory589 import VariantKey589
from .cross_zone_validation630 import CrossZoneSequence630, trigger_history632
from .replay import require_utc
from .unified_mode459 import _typed


@dataclass(frozen=True)
class EventScope639:
    instrument_id: str
    exchange: str
    variant: VariantKey589

    def __post_init__(self) -> None:
        if not self.instrument_id or not self.exchange or type(self.variant) is not VariantKey589:
            raise ValueError("MST_639_EXACT_EVENT_SCOPE")


@dataclass(frozen=True)
class DetectorEvent639:
    observed_utc: datetime
    private_witness: TriggerWitness593
    code_sha: str
    profile_sha: str

    def __post_init__(self) -> None:
        require_utc(self.observed_utc)
        if type(self.private_witness) is not TriggerWitness593:
            raise ValueError("MST_639_EXACT_RF_WITNESS")
        w=self.private_witness
        for bar in (w.private_bar,w.private_confirmation_bar):
            if bar is None:
                continue
            known=bar.observation_revision.first_known_time_utc
            if bar.verified_at_utc is None or max(known,bar.bar_end_utc,bar.verified_at_utc)>self.observed_utc:
                raise ValueError("MST_639_CAUSAL_EVENT_TIME")

    @property
    def scope(self) -> EventScope639:
        k=self.private_witness.private_bar.market_bar_key
        return EventScope639(k.instrument_id,k.exchange,self.private_witness.key)

    @property
    def first_actionable_utc(self) -> None:
        return None


def events639(sequence: CrossZoneSequence630) -> tuple[DetectorEvent639,...]:
    plan=sequence.private_plan
    if tuple(f.cutoff_utc for f in sequence.private_frames)!=plan.scoring_cutoffs_utc:
        raise ValueError("MST_639_EXACT_REPLAY_CUTOFFS")
    return tuple(DetectorEvent639(x.first_observed_utc,x.private_witness,
        plan.profile.code_git_sha,plan.profile.configuration_sha256) for x in trigger_history632(sequence))


@dataclass(frozen=True)
class LabelProtocol640:
    protocol_id: str
    frozen_utc: datetime
    early_seconds: int
    late_seconds: int
    horizon_seconds: int

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not self.protocol_id:
            raise ValueError("MST_640_LABEL_PROTOCOL_ID")
        for n in (self.early_seconds,self.late_seconds,self.horizon_seconds):
            if type(n) is not int or not 0<=n<=31_536_000:
                raise ValueError("MST_640_BOUNDED_SECONDS")
        if self.horizon_seconds==0:
            raise ValueError("MST_640_POSITIVE_HORIZON")


@dataclass(frozen=True)
class SyntheticLabel640:
    label_id: str
    scope: EventScope639
    target_utc: datetime
    known_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.target_utc)
        require_utc(self.known_utc)
        if not self.label_id or type(self.scope) is not EventScope639:
            raise ValueError("MST_640_EXACT_LABEL")
        if self.known_utc<self.target_utc:
            raise ValueError("MST_640_LABEL_KNOWN_BEFORE_TARGET")

    def mature(self, protocol: LabelProtocol640, as_of: datetime) -> bool:
        require_utc(as_of)
        return max(self.known_utc,self.target_utc+timedelta(seconds=protocol.horizon_seconds))<=as_of


@dataclass(frozen=True)
class CoverageWindow641:
    scope: EventScope639
    symbol_day_id: str
    start_utc: datetime
    end_utc: datetime
    detector_complete: bool
    labels_complete: bool

    def __post_init__(self) -> None:
        require_utc(self.start_utc)
        require_utc(self.end_utc)
        if type(self.scope) is not EventScope639 or not self.symbol_day_id or self.end_utc<=self.start_utc:
            raise ValueError("MST_641_EXACT_COVERAGE_WINDOW")
        if type(self.detector_complete) is not bool or type(self.labels_complete) is not bool:
            raise ValueError("MST_641_EXPLICIT_COVERAGE_FLAGS")

    def covers(self, start: datetime, end: datetime) -> bool:
        return self.detector_complete and self.labels_complete and self.start_utc<=start<=end<=self.end_utc


def coverage641(scope: EventScope639, windows: tuple[CoverageWindow641,...]) -> tuple[CoverageWindow641,...]:
    if type(windows) is not tuple or any(type(w) is not CoverageWindow641 or w.scope!=scope for w in windows):
        raise ValueError("MST_641_EXACT_COVERAGE_SCOPE")
    ordered=tuple(sorted(windows,key=lambda w:w.start_utc))
    if len({w.symbol_day_id for w in ordered})!=len(ordered):
        raise ValueError("MST_641_DUPLICATE_SYMBOL_DAY")
    if any(a.end_utc>b.start_utc for a,b in zip(ordered,ordered[1:])):
        raise ValueError("MST_641_OVERLAPPING_WINDOWS")
    return ordered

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


@dataclass(frozen=True)
class EventCohort642:
    scope: EventScope639
    protocol: LabelProtocol640
    as_of: datetime
    events: tuple[DetectorEvent639,...]
    labels: tuple[SyntheticLabel640,...]
    coverage: tuple[CoverageWindow641,...]
    scorable_events: tuple[int,...]
    scorable_labels: tuple[int,...]


def _covered642(windows: tuple[CoverageWindow641,...], start: datetime, end: datetime) -> bool:
    return any(w.covers(start,end) for w in windows)


def cohort642(scope: EventScope639, protocol: LabelProtocol640, as_of: datetime, *,
              events: tuple[DetectorEvent639,...], labels: tuple[SyntheticLabel640,...],
              windows: tuple[CoverageWindow641,...]) -> EventCohort642:
    require_utc(as_of)
    if type(protocol) is not LabelProtocol640 or protocol.frozen_utc>as_of:
        raise ValueError("MST_642_FROZEN_PROTOCOL")
    if type(events) is not tuple or type(labels) is not tuple:
        raise ValueError("MST_642_IMMUTABLE_INVENTORY")
    if any(type(e) is not DetectorEvent639 or e.scope!=scope for e in events):
        raise ValueError("MST_642_EVENT_SCOPE")
    if any(type(l) is not SyntheticLabel640 or l.scope!=scope for l in labels):
        raise ValueError("MST_642_LABEL_SCOPE")
    if len({(e.private_witness.event_id,e.private_witness.private_bar.market_bar_key) for e in events})!=len(events):
        raise ValueError("MST_642_DUPLICATE_LOGICAL_EVENT")
    if len({l.label_id for l in labels})!=len(labels):
        raise ValueError("MST_642_DUPLICATE_LABEL")
    if any(e.observed_utc<protocol.frozen_utc or e.observed_utc>as_of for e in events):
        raise ValueError("MST_642_EVENT_OUTSIDE_FROZEN_WINDOW")
    if any(l.target_utc<protocol.frozen_utc for l in labels):
        raise ValueError("MST_642_LABEL_BEFORE_FREEZE")
    if len({(e.code_sha,e.profile_sha) for e in events})>1:
        raise ValueError("MST_642_MIXED_PROFILE")
    covered=coverage641(scope,windows)
    if any(w.end_utc>as_of or w.start_utc<protocol.frozen_utc for w in covered):
        raise ValueError("MST_642_COVERAGE_OUTSIDE_FROZEN_WINDOW")
    early=timedelta(seconds=protocol.early_seconds)
    late=timedelta(seconds=protocol.late_seconds)
    horizon=timedelta(seconds=protocol.horizon_seconds)
    ei=tuple(i for i,e in enumerate(events) if _covered642(covered,e.observed_utc-late,e.observed_utc+early+horizon))
    li=tuple(i for i,l in enumerate(labels) if l.mature(protocol,as_of)
             and _covered642(covered,l.target_utc-early,l.target_utc+max(late,horizon)))
    return EventCohort642(scope,protocol,as_of,events,labels,covered,ei,li)


@dataclass(frozen=True)
class EventMatch643:
    pairs: tuple[tuple[int,int],...]
    unresolved_events: tuple[int,...]
    unresolved_labels: tuple[int,...]


def _edge643(e: DetectorEvent639, label: SyntheticLabel640, protocol: LabelProtocol640) -> bool:
    lead=label.target_utc-e.observed_utc
    return -timedelta(seconds=protocol.late_seconds)<=lead<=timedelta(seconds=protocol.early_seconds)


def match643(cohort: EventCohort642) -> EventMatch643:
    edges=tuple((i,j) for i,e in enumerate(cohort.events) for j,l in enumerate(cohort.labels)
                if _edge643(e,l,cohort.protocol))
    em={i for i,_ in edges}
    lm={j for _,j in edges}
    pairs=tuple((i,j) for i,j in edges if i in cohort.scorable_events and j in cohort.scorable_labels
                and sum(a==i for a,_ in edges)==1 and sum(b==j for _,b in edges)==1)
    pe={i for i,_ in pairs}
    pl={j for _,j in pairs}
    ue=tuple(i for i in range(len(cohort.events)) if i not in cohort.scorable_events or (i in em and i not in pe))
    ul=tuple(j for j in range(len(cohort.labels)) if j not in cohort.scorable_labels or (j in lm and j not in pl))
    return EventMatch643(pairs,ue,ul)


@dataclass(frozen=True)
class EventCounts644:
    matched: int
    false_alerts: int
    missed: int
    unresolved_events: int
    unresolved_labels: int


def counts644(cohort: EventCohort642) -> EventCounts644:
    m=match643(cohort)
    return EventCounts644(len(m.pairs),len(cohort.events)-len(m.pairs)-len(m.unresolved_events),
        len(cohort.labels)-len(m.pairs)-len(m.unresolved_labels),len(m.unresolved_events),len(m.unresolved_labels))


def _ratio645(n: int, d: int) -> Fraction|None:
    return Fraction(n,d) if d else None


def precision_recall645(cohort: EventCohort642) -> tuple[Fraction|None,Fraction|None]:
    c=counts644(cohort)
    precision=_ratio645(c.matched,c.matched+c.false_alerts)
    recall=_ratio645(c.matched,c.matched+c.missed)
    return precision,recall


@dataclass(frozen=True)
class Exposure646:
    requested_symbol_days: int
    complete_symbol_days: int
    false_alerts_per_complete_symbol_day: Fraction|None


def exposure646(cohort: EventCohort642) -> Exposure646:
    count=sum(w.detector_complete and w.labels_complete for w in cohort.coverage)
    return Exposure646(len(cohort.coverage),count,_ratio645(counts644(cohort).false_alerts,count))


def lead_times647(cohort: EventCohort642) -> tuple[timedelta,...]:
    return tuple(cohort.labels[j].target_utc-cohort.events[i].observed_utc
                 for i,j in match643(cohort).pairs)


def _fraction648(value: Fraction|None) -> tuple[int,int]|None:
    return None if value is None else (value.numerator,value.denominator)


def report648(cohort: EventCohort642) -> dict[str,object]:
    encode=cast(Callable[[object],object],_typed)
    digest=sha256(json.dumps(encode(cohort),ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    c=counts644(cohort)
    precision,recall=precision_recall645(cohort)
    exposure=exposure646(cohort)
    return {"schema":"mst.private.synthetic_detector_events.v1","input_sha256":digest,
        "matched":c.matched,"false_alerts":c.false_alerts,"missed":c.missed,
        "unresolved_events":c.unresolved_events,"unresolved_labels":c.unresolved_labels,
        "precision":_fraction648(precision),"recall":_fraction648(recall),
        "requested_symbol_days":exposure.requested_symbol_days,"complete_symbol_days":exposure.complete_symbol_days,
        "false_alerts_per_complete_symbol_day":_fraction648(exposure.false_alerts_per_complete_symbol_day),
        "lead_lag_microseconds":tuple((x.days*86400+x.seconds)*1_000_000+x.microseconds for x in lead_times647(cohort)),
        "source_released":False,"oos_qualified":False,"validation_qualified":False,
        "production_qualified":False,"publication_allowed":False,"decision":"NO_TRADE"}

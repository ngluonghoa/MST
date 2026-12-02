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


@dataclass(frozen=True)
class PhasePlan651:
    scope: EventScope639
    code_sha: str
    profile_sha: str
    frozen_utc: datetime
    as_of: datetime
    horizon_seconds: int

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        require_utc(self.as_of)
        if type(self.scope) is not EventScope639 or self.frozen_utc>=self.as_of:
            raise ValueError("MST_651_EXACT_PHASE_PLAN")
        if not re.fullmatch("[a-f0-9]{40}",self.code_sha) or not re.fullmatch("[a-f0-9]{64}",self.profile_sha):
            raise ValueError("MST_651_EXACT_PROFILE_DIGEST")
        if type(self.horizon_seconds) is not int or not 1<=self.horizon_seconds<=31_536_000:
            raise ValueError("MST_651_BOUNDED_HORIZON")


PhaseRecord651=PhaseObservation649|PhaseInvalidation650


@dataclass(frozen=True)
class PhaseInventory651:
    plan: PhasePlan651
    records: tuple[PhaseRecord651,...]
    coverage: tuple[CoverageWindow641,...]


def _record_scope651(plan: PhasePlan651, records: tuple[PhaseRecord651,...]) -> None:
    if type(records) is not tuple or len(records)>4096:
        raise ValueError("MST_651_BOUNDED_INVENTORY")
    if any(type(r) not in (PhaseObservation649,PhaseInvalidation650) for r in records):
        raise ValueError("MST_651_EXACT_RECORD_TYPE")
    if any(r.setup.scope!=plan.scope or not plan.frozen_utc<=r.observed_utc<=plan.as_of for r in records):
        raise ValueError("MST_651_OUTSIDE_PHASE_SCOPE")
    if len({r.event_id for r in records})!=len(records):
        raise ValueError("MST_651_DUPLICATE_EVENT_ID")
    if len({r.setup for r in records})!=len({r.setup.setup_id for r in records}):
        raise ValueError("MST_651_SETUP_ID_COLLISION")


def phase_inventory651(plan: PhasePlan651, records: tuple[PhaseRecord651,...], *,
                       windows: tuple[CoverageWindow641,...]) -> PhaseInventory651:
    if type(plan) is not PhasePlan651:
        raise ValueError("MST_651_EXACT_PLAN")
    _record_scope651(plan,records)
    c=coverage641(plan.scope,windows)
    if any(w.start_utc<plan.frozen_utc or w.end_utc>plan.as_of for w in c):
        raise ValueError("MST_651_COVERAGE_OUTSIDE_PLAN")
    ordered=tuple(sorted(records,key=lambda r:(r.setup.setup_id,r.observed_utc,r.event_id)))
    return PhaseInventory651(plan,ordered,c)


@dataclass(frozen=True)
class PhaseHistory652:
    setup: PhaseSetup649
    observations: tuple[PhaseObservation649,...]
    invalidation: PhaseInvalidation650|None


def _history652(setup: PhaseSetup649, records: tuple[PhaseRecord651,...]) -> PhaseHistory652:
    phases=tuple(SyntheticPhase649)
    if any(a.observed_utc>=b.observed_utc for a,b in zip(records,records[1:])):
        raise ValueError("MST_652_UNRESOLVED_PHASE_ORDER")
    observations: list[PhaseObservation649]=[]
    invalidation=None
    for r in records:
        if invalidation is not None:
            raise ValueError("MST_652_SETUP_ALREADY_INVALIDATED")
        if isinstance(r,PhaseInvalidation650):
            invalidation=r
        else:
            if observations and phases.index(r.phase)<phases.index(observations[-1].phase):
                raise ValueError("MST_652_PHASE_REGRESSION")
            observations.append(r)
    return PhaseHistory652(setup,tuple(observations),invalidation)


def phase_history652(inventory: PhaseInventory651) -> tuple[PhaseHistory652,...]:
    grouped: dict[PhaseSetup649,list[PhaseRecord651]]={}
    for r in inventory.records:
        grouped.setdefault(r.setup,[]).append(r)
    return tuple(_history652(k,tuple(v)) for k,v in grouped.items())


@dataclass(frozen=True)
class PhaseTimes653:
    candidate_utc: datetime|None
    early_utc: datetime|None
    confirmed_utc: datetime|None
    invalidated_utc: datetime|None


def phase_times653(history: PhaseHistory652) -> PhaseTimes653:
    first: dict[SyntheticPhase649,datetime]={}
    for r in history.observations:
        first.setdefault(r.phase,r.observed_utc)
    return PhaseTimes653(first.get(SyntheticPhase649.CANDIDATE),first.get(SyntheticPhase649.EARLY),
                         first.get(SyntheticPhase649.CONFIRMED),
                         history.invalidation.observed_utc if history.invalidation is not None else None)


class PhaseOutcome654(str,Enum):
    CONVERTED="CONVERTED"
    INVALIDATED="INVALIDATED"
    EXPIRED="EXPIRED"
    CENSORED="CENSORED"
    UNRESOLVED="UNRESOLVED"
    NO_WARNING="NO_WARNING"


@dataclass(frozen=True)
class PhaseConversion654:
    setup: PhaseSetup649
    warning_utc: datetime|None
    outcome: PhaseOutcome654
    terminal_utc: datetime|None


def _conversion654(inventory: PhaseInventory651, h: PhaseHistory652,
                   warning: SyntheticPhase649) -> PhaseConversion654:
    times=phase_times653(h)
    start=times.candidate_utc if warning is SyntheticPhase649.CANDIDATE else times.early_utc
    if start is None:
        return PhaseConversion654(h.setup,None,PhaseOutcome654.NO_WARNING,None)
    deadline=start+timedelta(seconds=inventory.plan.horizon_seconds)
    if times.confirmed_utc is not None and times.confirmed_utc<=deadline:
        end,outcome=times.confirmed_utc,PhaseOutcome654.CONVERTED
    elif times.invalidated_utc is not None and times.invalidated_utc<=deadline:
        end,outcome=times.invalidated_utc,PhaseOutcome654.INVALIDATED
    elif inventory.plan.as_of<deadline:
        return PhaseConversion654(h.setup,start,PhaseOutcome654.CENSORED,None)
    else:
        end,outcome=deadline,PhaseOutcome654.EXPIRED
    if not any(w.covers(start,end) for w in inventory.coverage):
        return PhaseConversion654(h.setup,start,PhaseOutcome654.UNRESOLVED,None)
    return PhaseConversion654(h.setup,start,outcome,end)


def conversions654(inventory: PhaseInventory651, warning: SyntheticPhase649) -> tuple[PhaseConversion654,...]:
    if type(warning) is not SyntheticPhase649 or warning is SyntheticPhase649.CONFIRMED:
        raise ValueError("MST_654_EXPLICIT_WARNING_PHASE")
    return tuple(_conversion654(inventory,h,warning) for h in phase_history652(inventory))


@dataclass(frozen=True)
class PhaseConversionStats655:
    converted: int
    invalidated: int
    expired: int
    censored: int
    unresolved: int
    no_warning: int
    rate: Fraction|None


def conversion_stats655(inventory: PhaseInventory651, warning: SyntheticPhase649) -> PhaseConversionStats655:
    results=conversions654(inventory,warning)
    counts={outcome:sum(r.outcome is outcome for r in results) for outcome in PhaseOutcome654}
    converted=counts[PhaseOutcome654.CONVERTED]
    resolved=converted+counts[PhaseOutcome654.INVALIDATED]+counts[PhaseOutcome654.EXPIRED]
    return PhaseConversionStats655(converted,counts[PhaseOutcome654.INVALIDATED],counts[PhaseOutcome654.EXPIRED],
        counts[PhaseOutcome654.CENSORED],counts[PhaseOutcome654.UNRESOLVED],counts[PhaseOutcome654.NO_WARNING],
        Fraction(converted,resolved) if resolved else None)


def warning_latencies656(inventory: PhaseInventory651, warning: SyntheticPhase649) -> tuple[timedelta,...]:
    out=[]
    for r in conversions654(inventory,warning):
        if r.outcome is PhaseOutcome654.CONVERTED and r.warning_utc is not None and r.terminal_utc is not None:
            out.append(r.terminal_utc-r.warning_utc)
    return tuple(out)


def phase_geometry657(sequence: CrossZoneSequence630) -> dict[str,object]:
    plan=sequence.private_plan
    if tuple(f.cutoff_utc for f in sequence.private_frames)!=plan.scoring_cutoffs_utc:
        raise ValueError("MST_657_EXACT_REPLAY_CUTOFFS")
    requested={VariantKey589(r.zone_id,r.strategy,r.variant_id) for r in plan.profile.requests}
    if len(requested)!=len(plan.profile.requests):
        raise ValueError("MST_657_DUPLICATE_REQUESTS")
    counts=dict.fromkeys(PHASES,0)
    unavailable=0
    for frame in sequence.private_frames:
        if frame.private_preview is None:
            unavailable+=len(requested)
            continue
        rows=tuple(e for e in frame.private_preview.private_evidence if e.private_variant.key in requested)
        if len(rows)!=len(requested) or {e.private_variant.key for e in rows}!=requested:
            raise ValueError("MST_657_EXACT_VARIANT_INVENTORY")
        for e in rows:
            if not e.completed_phases:
                unavailable+=1
            for phase in e.completed_phases:
                if phase not in counts:
                    raise ValueError("MST_657_UNKNOWN_PHASE")
                counts[phase]+=1
    return {"requested_slots":len(requested)*len(sequence.private_frames),"unavailable_slots":unavailable,
            "geometry_counts":counts,"phase_promotion_allowed":False,"decision":"NO_TRADE"}


def _conversion_report658(inventory: PhaseInventory651, warning: SyntheticPhase649) -> dict[str,object]:
    s=conversion_stats655(inventory,warning)
    rate=None if s.rate is None else (s.rate.numerator,s.rate.denominator)
    return {"converted":s.converted,"invalidated":s.invalidated,"expired":s.expired,"censored":s.censored,
            "unresolved":s.unresolved,"no_warning":s.no_warning,"rate":rate,
            "latency_microseconds":tuple((t.days*86400+t.seconds)*1_000_000+t.microseconds
                for t in warning_latencies656(inventory,warning))}


def phase_report658(inventory: PhaseInventory651) -> dict[str,object]:
    encode=cast(Callable[[object],object],_typed)
    digest=sha256(json.dumps(encode(inventory),ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    return {"schema":"mst.private.synthetic_detector_phase.v1","input_sha256":digest,
            "candidate":_conversion_report658(inventory,SyntheticPhase649.CANDIDATE),
            "early":_conversion_report658(inventory,SyntheticPhase649.EARLY),
            "source_released":False,"validation_qualified":False,"oos_qualified":False,
            "production_qualified":False,"publication_allowed":False,"decision":"NO_TRADE"}

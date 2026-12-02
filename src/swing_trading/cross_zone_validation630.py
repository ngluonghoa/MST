"""§630 chronological cross-zone replay; private fictional/candidate evidence only."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, cast

from .market_data import MarketBarKey, Timeframe
from .private_multitf_readiness import BASELINE_CORE_TF, BaselineResolvedInputs, PrivateMultiTfDenied
from .source_quality import CanonicalCandleV12, ResolvedBarSnapshotV12
from .unified_mode459 import EngineMode
from .candidate_events591 import TriggerWitness593, inspect_trigger593, OriginWitness591, inspect_origin591, CandidateSelection594, CandidateConflict595
from .position_risk596 import (CrossZonePreview598, evaluate_cross_zone598,
    AggregateBudget598, AggregateRisk598, aggregate_risk598,
    PositionSnapshot596, ProtectiveExit597, inspect_protective_exit597)
from .contracts import Strategy
from .candidate_inventory589 import VariantKey589
from .validation_replay461 import ValidationPlan461, _key_inventory461, _group_rows461, _resolved_bucket461


@dataclass(frozen=True)
class CrossZoneFrame630:
    cutoff_utc: datetime
    reason: str
    private_inputs: BaselineResolvedInputs|None
    private_preview: CrossZonePreview598|None


@dataclass(frozen=True)
class CrossZoneSequence630:
    private_plan: ValidationPlan461
    private_frames: tuple[CrossZoneFrame630,...]

    @property
    def action_eligible(self) -> bool:
        return False

    def safe_summary(self) -> dict[str,object]:
        previews=tuple(f.private_preview for f in self.private_frames if f.private_preview is not None)
        evidence=tuple(e for p in previews for e in p.private_evidence)
        return {"schema":"mst.private.cross_zone_validation.v1", "frames":len(self.private_frames),
                "evaluated_frames":len(previews), "blocked_frames":len(self.private_frames)-len(previews),
                "complete_candidates":sum(e.complete for e in evidence),
                "unrequested_variants":sum(e.reason=="NOT_REQUESTED" for e in evidence),
                "incomplete_requested_variants":sum(not e.complete and e.reason!="NOT_REQUESTED" for e in evidence),
                "source_released":False,"oos_qualified":False,"validation_qualified":False,
                "production_qualified":False,"publication_allowed":False,"decision":"NO_TRADE"}


def replay_cross_zone630(plan: ValidationPlan461, *, instrument_id: str, exchange: str,
                         m5_armed: bool, market_bar_keys: tuple[MarketBarKey,...],
                         source_rows: tuple[CanonicalCandleV12,...]) -> CrossZoneSequence630:
    if type(plan) is not ValidationPlan461 or type(m5_armed) is not bool:
        raise ValueError("MST_630_EXACT_SCOPE")
    if plan.profile.trend_plan is not None:
        raise ValueError("MST_630_EXPLICIT_VARIANT_PROFILE_ONLY")
    frames=BASELINE_CORE_TF+((Timeframe.M5,) if m5_armed else ())
    BaselineResolvedInputs(instrument_id=instrument_id,exchange=exchange,m5_armed=m5_armed,
                           as_of_utc=plan.frozen_at_utc,buckets=tuple((tf,()) for tf in frames))
    inventory=cast(Callable[...,dict[Timeframe,tuple[MarketBarKey,...]]],_key_inventory461)(
        market_bar_keys,instrument_id=instrument_id,exchange=exchange,frames=frames)
    grouped=cast(Callable[...,dict[MarketBarKey,tuple[CanonicalCandleV12,...]]],_group_rows461)(
        market_bar_keys,source_rows)
    resolve=cast(Callable[...,tuple[ResolvedBarSnapshotV12,...]],_resolved_bucket461)
    out=[]
    for cutoff in plan.scoring_cutoffs_utc:
        buckets=tuple((tf,resolve(keys,grouped,cutoff)) for tf,keys in inventory.items())
        try:
            inputs=BaselineResolvedInputs(instrument_id=instrument_id,exchange=exchange,
                                          m5_armed=m5_armed,as_of_utc=cutoff,buckets=buckets)
        except PrivateMultiTfDenied:
            out.append(CrossZoneFrame630(cutoff,"INPUT_DENIED_UNVERIFIED",None,None))
            continue
        preview=evaluate_cross_zone598(inputs,mode=EngineMode.VALIDATION,profile=plan.profile)
        out.append(CrossZoneFrame630(cutoff,"CANDIDATE_ONLY_UNVERIFIED",inputs,preview))
    return CrossZoneSequence630(plan,tuple(out))


@dataclass(frozen=True)
class ObservedTrigger632:
    first_observed_utc: datetime
    private_witness: TriggerWitness593


def _triggers632(frame: CrossZoneFrame630) -> tuple[TriggerWitness593,...]:
    if frame.private_inputs is None or frame.private_preview is None:
        return ()
    out=[]
    for e in frame.private_preview.private_evidence:
        w=inspect_trigger593(frame.private_inputs,e)
        if w is not None:
            out.append(w)
    return tuple(out)


def trigger_history632(sequence: CrossZoneSequence630) -> tuple[ObservedTrigger632,...]:
    """Distinct exact witnesses, never backdate detection to the source bar."""
    seen: set[TriggerWitness593]=set()
    out=[]
    for frame in sequence.private_frames:
        for witness in _triggers632(frame):
            if witness not in seen:
                seen.add(witness)
                out.append(ObservedTrigger632(frame.cutoff_utc,witness))
    return tuple(out)


@dataclass(frozen=True)
class TriggerChange633:
    observed_at_utc: datetime
    state: str
    private_witness: TriggerWitness593


def trigger_changes633(sequence: CrossZoneSequence630) -> tuple[TriggerChange633,...]:
    """Unavailable or changed evidence is not a confirmed negative label."""
    previous: tuple[TriggerWitness593,...]=()
    out=[]
    for frame in sequence.private_frames:
        current=_triggers632(frame)
        for witness in previous:
            if witness not in current:
                out.append(TriggerChange633(frame.cutoff_utc,"NO_LONGER_OBSERVED_UNVERIFIED",witness))
        for witness in current:
            if witness not in previous:
                out.append(TriggerChange633(frame.cutoff_utc,"OBSERVED_CANDIDATE",witness))
        previous=current
    return tuple(out)


@dataclass(frozen=True)
class ObservedOrigin634:
    first_observed_utc: datetime
    private_origin: OriginWitness591


def origin_history634(sequence: CrossZoneSequence630) -> tuple[ObservedOrigin634,...]:
    seen: set[OriginWitness591]=set()
    out=[]
    for frame in sequence.private_frames:
        if frame.private_inputs is None or frame.private_preview is None:
            continue
        for evidence in frame.private_preview.private_evidence:
            w=inspect_origin591(frame.private_inputs,evidence)
            if w is not None and w not in seen:
                seen.add(w)
                out.append(ObservedOrigin634(frame.cutoff_utc,w))
    return tuple(out)


@dataclass(frozen=True)
class SelectionChange635:
    observed_at_utc: datetime
    state: str
    private_selection: CandidateSelection594


def selection_changes635(sequence: CrossZoneSequence630) -> tuple[SelectionChange635,...]:
    previous: tuple[CandidateSelection594,...]=()
    out=[]
    for frame in sequence.private_frames:
        preview=frame.private_preview
        current=preview.private_selections if preview is not None else ()
        for item in previous:
            if item not in current:
                out.append(SelectionChange635(frame.cutoff_utc,"NO_LONGER_OBSERVED_UNVERIFIED",item))
        for item in current:
            if item not in previous:
                out.append(SelectionChange635(frame.cutoff_utc,item.reason,item))
        previous=current
    return tuple(out)


@dataclass(frozen=True)
class ConflictChange636:
    observed_at_utc: datetime
    state: str
    private_conflict: CandidateConflict595


def conflict_changes636(sequence: CrossZoneSequence630) -> tuple[ConflictChange636,...]:
    previous: tuple[CandidateConflict595,...]=()
    out=[]
    for frame in sequence.private_frames:
        preview=frame.private_preview
        current=preview.private_conflicts if preview is not None else ()
        for item in previous:
            if item not in current:
                out.append(ConflictChange636(frame.cutoff_utc,"NO_LONGER_OBSERVED_UNVERIFIED",item))
        for item in current:
            if item not in previous:
                out.append(ConflictChange636(frame.cutoff_utc,item.reason,item))
        previous=current
    return tuple(out)


@dataclass(frozen=True)
class RiskRequest637:
    cutoff_utc: datetime
    budget: AggregateBudget598
    representatives: tuple[VariantKey589,...]


@dataclass(frozen=True)
class RiskFrame637:
    cutoff_utc: datetime
    private_risk: AggregateRisk598|None
    reason: str


def risk_replay637(sequence: CrossZoneSequence630, *,
                   requests: tuple[RiskRequest637,...]) -> tuple[RiskFrame637,...]:
    if type(requests) is not tuple or any(type(r) is not RiskRequest637 for r in requests):
        raise ValueError("MST_637_EXACT_RISK_REQUESTS")
    by_cutoff={r.cutoff_utc:r for r in requests}
    cutoffs={f.cutoff_utc for f in sequence.private_frames}
    if len(by_cutoff)!=len(requests) or not set(by_cutoff)<=cutoffs:
        raise ValueError("MST_637_EXACT_RISK_CUTOFFS")
    out=[]
    for frame in sequence.private_frames:
        req=by_cutoff.get(frame.cutoff_utc)
        if req is None or frame.private_inputs is None or frame.private_preview is None:
            reason="RISK_REQUEST_NOT_PROVIDED" if req is None else "INPUT_DENIED_UNVERIFIED"
            out.append(RiskFrame637(frame.cutoff_utc,None,reason))
            continue
        risk=aggregate_risk598(frame.private_inputs,frame.private_preview.private_evidence,
                               budget=req.budget,representatives=req.representatives)
        out.append(RiskFrame637(frame.cutoff_utc,risk,risk.reason))
    return tuple(out)


@dataclass(frozen=True)
class ExitRequest638:
    cutoff_utc: datetime
    strategy: Strategy
    snapshots: tuple[PositionSnapshot596,...]
    max_age_seconds: int
    timeframe: Timeframe


@dataclass(frozen=True)
class ExitFrame638:
    cutoff_utc: datetime
    private_exit: ProtectiveExit597|None
    reason: str


def exit_replay638(sequence: CrossZoneSequence630, *,
                   requests: tuple[ExitRequest638,...]) -> tuple[ExitFrame638,...]:
    if type(requests) is not tuple or any(type(r) is not ExitRequest638 for r in requests):
        raise ValueError("MST_638_EXACT_EXIT_REQUESTS")
    by_cutoff={r.cutoff_utc:r for r in requests}
    cutoffs={f.cutoff_utc for f in sequence.private_frames}
    if len(by_cutoff)!=len(requests) or not set(by_cutoff)<=cutoffs:
        raise ValueError("MST_638_EXACT_EXIT_CUTOFFS")
    out=[]
    for frame in sequence.private_frames:
        req=by_cutoff.get(frame.cutoff_utc)
        if req is None or frame.private_inputs is None:
            reason="EXIT_REQUEST_NOT_PROVIDED" if req is None else "INPUT_DENIED_UNVERIFIED"
            out.append(ExitFrame638(frame.cutoff_utc,None,reason))
            continue
        result=inspect_protective_exit597(frame.private_inputs,strategy=req.strategy,
            snapshots=req.snapshots,max_age_seconds=req.max_age_seconds,timeframe=req.timeframe)
        out.append(ExitFrame638(frame.cutoff_utc,result,result.reason))
    return tuple(out)

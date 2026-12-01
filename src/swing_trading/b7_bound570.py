"""§570 B7 exact closed support/early/RF witness chain; candidate only."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import cast, Callable

from .b2_context516 import eligible516, rows516
from .b7_support_preview409 import B7SupportPlan409, B7ConfirmPlan412, B7SupportIngredient409, B7SupportState409, B7SupportPreview409, inspect_b7_support_preview
from .causal_structure_geometry import _cross_tf_identity
from .contracts import Strategy
from .market_data import PriceBasis, Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B7BoundPlan570:
    prior: B7SupportPlan409
    policy_version: str
    known_at_utc: datetime
    early_event_id: str
    early_revision: str
    early_known_at_utc: datetime
    rf_event_id: str
    rf_revision: str
    rf_known_at_utc: datetime


@dataclass(frozen=True)
class B7BoundIngredient570:
    state: RangeState385
    reason: str
    private_prior: B7SupportIngredient409
    private_rc: B7SupportIngredient409 | None = None
    private_early: B7SupportIngredient409 | None = None
    private_rf_bar: CanonicalCandleV12 | None = None
    private_early_bar: CanonicalCandleV12 | None = None
    private_pivot: Decimal | None = None
    private_floor: Decimal | None = None


def _validate570(p: B7BoundPlan570) -> None:
    if type(p) is not B7BoundPlan570 or type(p.prior) is not B7SupportPlan409:
        raise ValueError("MST_570_EXACT_PRIOR")
    if type(p.prior.rf) is not B7ConfirmPlan412:
        raise ValueError("MST_570_EXACT_RF")
    if any(type(v) is not str or not v.strip() for v in
           (p.policy_version,p.early_event_id,p.early_revision,p.rf_event_id,p.rf_revision)):
        raise ValueError("MST_570_EXPLICIT_EVENT_AND_POLICY")
    if any(type(v) is not datetime or v.utcoffset()!=timedelta(0) for v in
           (p.known_at_utc,p.early_known_at_utc,p.rf_known_at_utc)):
        raise ValueError("MST_570_EXACT_UTC_CLOCK")


def _event570(bar: CanonicalCandleV12, event: str, revision: str, known: datetime) -> bool:
    return (bar.market_bar_key.price_basis is PriceBasis.RAW
            and bar.source_event_ids.count(event)==1
            and bar.observation_revision.source_revision_or_payload_digest==revision
            and bar.verified_at_utc==known)


def _phases570(phases: dict[str,B7SupportIngredient409]) -> bool:
    if set(phases)!={"R0","R_C","R_E","R_F"}:
        return False
    a,b,c,d=(phases[x] for x in ("R0","R_C","R_E","R_F"))
    return (all(type(x) is B7SupportIngredient409 for x in (a,b,c,d))
            and a.state is B7SupportState409.MATCH
            and b.state is B7SupportState409.DISTANCE and b.near_candidate is True
            and b.private_support is not None and b.private_support>0
            and b.private_atr is not None and b.private_atr>0
            and c.state is B7SupportState409.MATCH and d.state is B7SupportState409.MATCH
            and d.reason=="SUPPLIED_D1_WINDOW_SEQUENCE_ONLY")


def _bars570(inputs: BaselineResolvedInputs, p: B7BoundPlan570) -> tuple[CanonicalCandleV12, CanonicalCandleV12, CanonicalCandleV12, CanonicalCandleV12] | None:
    g=p.prior
    rf=g.rf
    if rf is None:
        raise ValueError("MST_570_EXACT_RF")
    early=rows516(inputs,Timeframe.M15)
    rows=rows516(inputs,rf.timeframe)
    i,j,k=g.target_index,rf.breakout_index,rf.history_start+rf.pivot_index
    if i+1>=len(early) or j>=len(rows) or k>=len(rows):
        return None
    b=eligible516(rows[j],inputs.as_of_utc)
    if b is None:
        return None
    a=eligible516(early[i+1],b.market_bar_key.bar_start_utc)
    if a is None:
        return None
    rc=eligible516(early[i],a.market_bar_key.bar_start_utc)
    pivot=eligible516(rows[k],b.market_bar_key.bar_start_utc)
    return (rc,a,b,pivot) if rc is not None and pivot is not None else None


def _bind570(inputs: BaselineResolvedInputs, p: B7BoundPlan570,
             phases: dict[str,B7SupportIngredient409]) -> B7BoundIngredient570:
    prior=phases["R_F"]
    if not _phases570(phases):
        state=RangeState385(prior.state.value) if prior.state is not B7SupportState409.MATCH else RangeState385.BLOCKED
        return B7BoundIngredient570(state,"B7_REQUIRED_PHASE_OR_TREND_SEQUENCE_INCOMPLETE",prior)
    bars=_bars570(inputs,p)
    if bars is None:
        return B7BoundIngredient570(RangeState385.BLOCKED,"B7_EXACT_CAUSAL_BARS_UNRESOLVED",prior)
    rc,a,b,pivot=bars
    identity=cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if (not _event570(a,p.early_event_id,p.early_revision,p.early_known_at_utc)
            or not _event570(b,p.rf_event_id,p.rf_revision,p.rf_known_at_utc)
            or p.early_event_id==p.rf_event_id
            or p.known_at_utc>rc.market_bar_key.bar_start_utc
            or not all(identity(x)==identity(b) for x in (rc,a,pivot))):
        return B7BoundIngredient570(RangeState385.BLOCKED,"B7_EVENT_POLICY_OR_SOURCE_SCOPE",prior)
    support=phases["R_C"].private_support
    if support is None:
        return B7BoundIngredient570(RangeState385.BLOCKED,"B7_SUPPORT_MISSING",prior)
    floor=min(support,rc.low,a.low)
    if not 0<floor<pivot.high<b.close:
        return B7BoundIngredient570(RangeState385.NONMATCH,"B7_SUPPORT_MICRO_HIGH_GEOMETRY",prior)
    return B7BoundIngredient570(RangeState385.MATCH,"B7_BOUND_EARLY_AND_RF_CANDIDATE_ONLY",
        prior,phases["R_C"],phases["R_E"],b,a,pivot.high,floor)


def inspect_b7_bound570_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B7BoundPlan570) -> RangeEnginePreview385:
    _validate570(plan)
    a=cast(Callable[..., B7SupportPreview409], inspect_b7_support_preview)(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    route,prior=a[-1]
    if route.phase!="R_F" or type(prior) is not B7SupportIngredient409:
        raise ValueError("MST_570_EXACT_RF_PROOF")
    phases={r.phase:p for r,p in a}
    if len(phases)!=len(a):
        raise ValueError("MST_570_DUPLICATE_PHASE")
    return RangeEnginePreview385(a[:-1]+((route,_bind570(inputs,plan,phases)),))

"""§519 B2 causal later micro-pivot breakout; geometry only, risk pending."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import (
    B2PivotPolicy516, B2Preview516, Rows516, eligible516, history516,
    pivot516, rows516, sequence516, route516, trend516, _policy516,
)
from .b2_early518 import B2EarlyPlan518, B2EarlyIngredient518, inspect_b2_early518_preview
from .causal_structure_geometry import StructureSide, _source_identity, _cross_tf_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2ConfirmPlan519:
    prior: B2EarlyPlan518
    timeframe: Timeframe
    history_start: int
    target_index: int
    pivot_index: int
    policy: B2PivotPolicy516
    d1_stop: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B2ConfirmIngredient519:
    state: S1State439
    reason: str
    private_prior: B2EarlyIngredient518
    private_pivot: Decimal | None = None
    private_confirmation: Decimal | None = None
    private_confirmed_at: datetime | None = None


def _validate519(p: B2ConfirmPlan519) -> None:
    if type(p) is not B2ConfirmPlan519 or type(p.prior) is not B2EarlyPlan518:
        raise ValueError("MST_519_EXACT_PLAN")
    if type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.H1, Timeframe.M15):
        raise ValueError("MST_519_EXPLICIT_FRAME")
    _policy516(p.policy)
    if any(type(i) is not int for i in (p.history_start,p.target_index,p.pivot_index,p.d1_stop)):
        raise ValueError("MST_519_EXACT_INDICES")
    if not 0 <= p.history_start <= p.pivot_index-p.policy.left_count:
        raise ValueError("MST_519_LEFT_WITNESS")
    if not p.pivot_index+p.policy.right_count < p.target_index < 512:
        raise ValueError("MST_519_RIGHT_WITNESS")
    if not p.prior.prior.prior.trend.stop <= p.d1_stop <= 512:
        raise ValueError("MST_519_D1_PREFIX")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_519_EVENT_ID")
    if type(p.event_known_at_utc) is not datetime or p.event_known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_519_EVENT_CLOCK")


def _trend519(inputs: BaselineResolvedInputs, p: B2ConfirmPlan519,
              target: CanonicalCandleV12) -> S1State439:
    window = replace(p.prior.prior.prior.trend,stop=p.d1_stop)
    history,state = history516(rows516(inputs,Timeframe.D1),window.start,window.stop,target)
    if history is None:
        return state
    return trend516(history,window,target.market_bar_key.bar_start_utc).state


def _path519(rows: Rows516, p: B2ConfirmPlan519, target: CanonicalCandleV12,
             early: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    known = early.verified_at_utc
    cutoff = target.market_bar_key.bar_start_utc
    if known is None or cutoff <= known:
        return None
    if any(s.market_bar_key.bar_start_utc >= known for s in rows[:p.history_start]):
        return None
    history = rows[p.history_start:p.target_index]
    bars = sequence516(history,cutoff)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    cross = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if identity(bars[0]) != identity(target) or cross(early) != cross(target):
        return None
    return bars


def _pivot519(rows: Rows516, p: B2ConfirmPlan519,
              target: CanonicalCandleV12) -> tuple[Decimal | None,S1State439]:
    history = rows[p.history_start:p.target_index]
    i = p.pivot_index-p.history_start
    cutoff = target.market_bar_key.bar_start_utc
    pivot,state = pivot516(history,i,p.policy,StructureSide.HIGH,cutoff)
    if state is not S1State439.MATCH or pivot.pivot_price is None:
        return None,state
    for j in range(i+1,len(history)-p.policy.right_count):
        _,later = pivot516(history,j,p.policy,StructureSide.HIGH,cutoff)
        if later is not S1State439.NONMATCH:
            return None,S1State439.BLOCKED
    return pivot.pivot_price,S1State439.MATCH


def _shape519(p: B2ConfirmPlan519, prior: B2EarlyIngredient518,
              bars: list[CanonicalCandleV12], target: CanonicalCandleV12,
              level: Decimal) -> B2ConfirmIngredient519:
    context = prior.private_prior.private_context
    support,floor = context.private_support,context.private_d1_hl
    if support is None or floor is None:
        return B2ConfirmIngredient519(S1State439.BLOCKED,"B2_SUPPORT_OR_FLOOR_MISSING",prior)
    if (p.event_id not in target.source_event_ids
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B2ConfirmIngredient519(S1State439.BLOCKED,"RF_EVENT_ID_REVISION_OR_CLOCK",prior)
    later = bars[p.pivot_index-p.history_start+1:]
    if (any(b.close < support or b.low < floor for b in bars+[target])
            or any(b.close > level for b in later) or target.close <= level):
        return B2ConfirmIngredient519(S1State439.NONMATCH,"RF_BREAK_OR_SUPPORT_FAILED",prior,level)
    return B2ConfirmIngredient519(S1State439.MATCH,"RF_GEOMETRY_ONLY_RISK_PENDING",prior,
                                  level,target.close,target.verified_at_utc)


def _confirm519(inputs: BaselineResolvedInputs, p: B2ConfirmPlan519,
                prior: B2EarlyIngredient518) -> B2ConfirmIngredient519:
    if prior.state is not S1State439.MATCH:
        return B2ConfirmIngredient519(S1State439.BLOCKED,"B2_R_E_NOT_MATCHED",prior)
    rows = rows516(inputs,p.timeframe)
    if p.target_index >= len(rows):
        return B2ConfirmIngredient519(S1State439.MISSING,"RF_TARGET_MISSING",prior)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    early = eligible516(rows516(inputs,Timeframe.M15)[p.prior.target_index],inputs.as_of_utc)
    if target is None or early is None:
        return B2ConfirmIngredient519(S1State439.BLOCKED,"RF_TARGET_NOT_CAUSAL",prior)
    bars = _path519(rows,p,target,early)
    if bars is None:
        return B2ConfirmIngredient519(S1State439.BLOCKED,"RF_PATH_NOT_CAUSAL",prior)
    state = _trend519(inputs,p,target)
    if state is not S1State439.MATCH:
        return B2ConfirmIngredient519(state,"RF_D1_TREND_NOT_INTACT",prior)
    level,state = _pivot519(rows,p,target)
    if level is None:
        return B2ConfirmIngredient519(state,"RF_MICRO_PIVOT_UNRESOLVED",prior)
    return _shape519(p,prior,bars,target,level)


def inspect_b2_confirm519_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B2ConfirmPlan519) -> B2Preview516:
    _validate519(plan)
    previous = inspect_b2_early518_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    prior = previous.assessments[-1][1]
    if type(prior) is not B2EarlyIngredient518:
        raise ValueError("MST_519_EXACT_EARLY_PROOF")
    return B2Preview516(previous.assessments+((route516(inputs,strategy,"R_F",plan.timeframe),_confirm519(inputs,plan,prior)),))

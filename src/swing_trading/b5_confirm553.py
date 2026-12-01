"""§553 B5 first later causal micro-high break after H1/D1 support hold."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import B2PivotPolicy516, Rows516, eligible516, history516, pivot516, rows516, sequence516, _policy516
from .b5_support552 import B5SupportPlan552, B5SupportIngredient552, inspect_b5_support552_preview
from .causal_structure_geometry import StructureSide, _cross_tf_identity, _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5ConfirmPlan553:
    prior: B5SupportPlan552
    timeframe: Timeframe
    history_start: int
    target_index: int
    high_index: int
    policy: B2PivotPolicy516
    support_stop: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B5ConfirmIngredient553:
    state: RangeState385
    reason: str
    private_prior: B5SupportIngredient552
    private_pivot: Decimal | None = None
    private_confirmation: Decimal | None = None
    private_confirmed_at: datetime | None = None
    private_candidate: CanonicalCandleV12 | None = None


def _validate553(p: B5ConfirmPlan553) -> None:
    if type(p) is not B5ConfirmPlan553 or type(p.prior) is not B5SupportPlan552:
        raise ValueError("MST_553_EXACT_SUPPORT")
    if type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.M15, Timeframe.H1):
        raise ValueError("MST_553_EXPLICIT_MICRO_FRAME")
    _policy516(p.policy)
    if any(type(v) is not int for v in (p.history_start,p.target_index,p.high_index,p.support_stop)):
        raise ValueError("MST_553_EXACT_INDICES")
    if not 0 <= p.history_start < p.target_index < 512:
        raise ValueError("MST_553_BOUNDED_MICRO_PATH")
    if not p.policy.left_count <= p.high_index < p.target_index-p.history_start-p.policy.right_count:
        raise ValueError("MST_553_PIVOT_WITNESS")
    if not p.prior.target_index < p.support_stop <= 512:
        raise ValueError("MST_553_SUPPORT_PREFIX")
    if p.timeframe is p.prior.timeframe and p.support_stop != p.target_index:
        raise ValueError("MST_553_SUPPORT_EXCLUDES_TARGET")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_553_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_553_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)


def _path553(rows: Rows516, p: B5ConfirmPlan553, base: B5SupportIngredient552,
             early: CanonicalCandleV12, target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    known, supported = early.verified_at_utc, base.private_support_known
    cutoff = target.market_bar_key.bar_start_utc
    if known is None or supported is None or supported > cutoff:
        return None
    if any(s.market_bar_key.bar_start_utc >= known for s in rows[:p.history_start]):
        return None
    bars = sequence516(rows[p.history_start:p.target_index],cutoff)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    same = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    cross = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if same(bars[0]) != same(target) or cross(early) != cross(target):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a,b in zip(bars,bars[1:]+[target])):
        return None
    return bars


def _support553(inputs: BaselineResolvedInputs, p: B5ConfirmPlan553,
                base: B5SupportIngredient552, target: CanonicalCandleV12) -> RangeState385:
    rows, state = history516(rows516(inputs,p.prior.timeframe),p.prior.history_start,p.support_stop,target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    path = sequence516(rows,target.market_bar_key.bar_start_utc)
    pivot = base.private_pivot
    if not path or pivot is None:
        return RangeState385.BLOCKED
    if any(b.close < pivot for b in path):
        return RangeState385.NONMATCH
    return RangeState385.MATCH


def _micro553(rows: Rows516, p: B5ConfirmPlan553,
              target: CanonicalCandleV12) -> tuple[Decimal | None,RangeState385]:
    prefix = rows[p.history_start:p.target_index]
    cutoff = target.market_bar_key.bar_start_utc
    found, state = pivot516(prefix,p.high_index,p.policy,StructureSide.HIGH,cutoff)
    if state is not S1State439.MATCH or found.pivot_price is None or found.witness_known_at_utc is None:
        return None,RangeState385.NONMATCH if state is S1State439.NONMATCH else RangeState385.BLOCKED
    for index in range(p.high_index+1,len(prefix)-p.policy.right_count):
        _, state = pivot516(prefix,index,p.policy,StructureSide.HIGH,cutoff)
        if state is not S1State439.NONMATCH:
            return None,RangeState385.BLOCKED
    return found.pivot_price,RangeState385.MATCH


def _shape553(p: B5ConfirmPlan553, base: B5SupportIngredient552,
              bars: list[CanonicalCandleV12], target: CanonicalCandleV12, level: Decimal) -> B5ConfirmIngredient553:
    pivot = base.private_pivot
    if pivot is None:
        return B5ConfirmIngredient553(RangeState385.BLOCKED,"RF_FORMER_PIVOT_MISSING",base)
    if (target.source_event_ids.count(p.event_id) != 1
            or p.event_id in (p.prior.event_id,p.prior.prior.event_id)
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B5ConfirmIngredient553(RangeState385.BLOCKED,"RF_MICRO_EVENT_REVISION_CLOCK",base)
    later = bars[p.high_index+p.policy.right_count+1:]
    if any(b.close < pivot for b in bars+[target]) or level < pivot:
        return B5ConfirmIngredient553(RangeState385.NONMATCH,"RF_RETEST_SUPPORT_LOST",base,level)
    if any(b.close > level for b in later) or target.close <= level:
        return B5ConfirmIngredient553(RangeState385.NONMATCH,"RF_NOT_FIRST_CLOSED_MICRO_BREAK",base,level)
    return B5ConfirmIngredient553(RangeState385.MATCH,"RF_MICRO_BREAK_CANDIDATE_ONLY",
                                  base,level,target.close,target.verified_at_utc,target)


def _confirm553(inputs: BaselineResolvedInputs,p: B5ConfirmPlan553,
                base: B5SupportIngredient552) -> B5ConfirmIngredient553:
    if base.state is not RangeState385.MATCH:
        return B5ConfirmIngredient553(RangeState385.BLOCKED,"RF_SUPPORT_NOT_MATCHED",base)
    rows = rows516(inputs,p.timeframe)
    if p.target_index >= len(rows):
        return B5ConfirmIngredient553(RangeState385.MISSING,"RF_MICRO_TARGET_MISSING",base)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    early = eligible516(rows516(inputs,Timeframe.M15)[p.prior.prior.target_index],inputs.as_of_utc)
    if target is None or early is None or early.verified_at_utc != base.private_prior.private_known:
        return B5ConfirmIngredient553(RangeState385.BLOCKED,"RF_TARGET_OR_EARLY_UNQUALIFIED",base)
    bars = _path553(rows,p,base,early,target)
    if bars is None:
        return B5ConfirmIngredient553(RangeState385.BLOCKED,"RF_MICRO_PATH_NOT_CAUSAL",base)
    state = _support553(inputs,p,base,target)
    if state is not RangeState385.MATCH:
        return B5ConfirmIngredient553(state,"RF_SUPPORT_PREFIX_UNRESOLVED",base)
    level,state = _micro553(rows,p,target)
    if level is None:
        return B5ConfirmIngredient553(state,"RF_MICRO_PIVOT_UNRESOLVED",base)
    return _shape553(p,base,bars,target,level)


def inspect_b5_confirm553_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                   variant_id: str, plan: B5ConfirmPlan553) -> RangeEnginePreview385:
    _validate553(plan)
    preview = inspect_b5_support552_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,base = preview.assessments[-1]
    if type(base) is not B5SupportIngredient552:
        raise ValueError("MST_553_EXACT_SUPPORT_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_confirm553(inputs,plan,base)),))

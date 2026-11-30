"""§539 B4 first supplied post-transition pullback; no executable entry."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import B2PivotPolicy516, Rows516, eligible516, pivot516, rows516, sequence516, _Router516
from .b4_transition538 import B4TransitionPlan538, B4TransitionIngredient538, inspect_b4_transition538_preview
from .causal_structure_geometry import PivotGeometry, StructureSide, TiePolicy, _cross_tf_identity
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4PullbackPlan539:
    context: B4TransitionPlan538
    history_start: int
    high_index: int
    low_index: int
    left_count: int
    right_count: int
    tie_policy: TiePolicy


@dataclass(frozen=True)
class B4PullbackIngredient539:
    state: RangeState385
    reason: str
    private_prior: B4TransitionIngredient538
    private_prior_bottom: Decimal | None = None
    private_pullback_high: Decimal | None = None
    private_pullback_low: Decimal | None = None
    private_event_id: str | None = None
    private_witness_known: datetime | None = None


def _validate539(p: B4PullbackPlan539) -> None:
    if type(p) is not B4PullbackPlan539 or type(p.context) is not B4TransitionPlan538:
        raise ValueError("MST_539_EXACT_PULLBACK_PLAN")
    if any(type(i) is not int for i in (p.history_start,p.high_index,p.low_index,p.left_count,p.right_count)):
        raise ValueError("MST_539_EXACT_INDICES")
    if not 1 <= p.left_count <= 40 or not 1 <= p.right_count <= 40 or type(p.tie_policy) is not TiePolicy:
        raise ValueError("MST_539_EXPLICIT_PIVOT_POLICY")
    if not 0 <= p.history_start or not p.left_count <= p.high_index < p.low_index:
        raise ValueError("MST_539_EXPLICIT_PIVOT_ORDER")
    if p.history_start+p.low_index+p.right_count >= 512:
        raise ValueError("MST_539_BOUNDED_WINDOW")


def _first539(history: Rows516, p: B4PullbackPlan539, side: StructureSide,
              start: int, stop: int, cutoff: datetime) -> tuple[int | None,PivotGeometry | None,RangeState385]:
    policy = B2PivotPolicy516(p.left_count,p.right_count,p.tie_policy)
    for index in range(start,stop):
        proof,state = pivot516(history,index,policy,side,cutoff)
        if state is S1State439.BLOCKED:
            return None,None,RangeState385.BLOCKED
        if state is S1State439.MATCH:
            return index,proof,RangeState385.MATCH
    return None,None,RangeState385.NONMATCH


def _path539(inputs: BaselineResolvedInputs,p: B4PullbackPlan539,
             witness: CanonicalCandleV12) -> tuple[Rows516,list[CanonicalCandleV12]] | None:
    rows = rows516(inputs,Timeframe.M15)
    known = p.context.event_known_at_utc
    stop = p.history_start+p.low_index+p.right_count+1
    cutoff = witness.verified_at_utc
    if cutoff is None or any(r.market_bar_key.bar_start_utc >= known for r in rows[:p.history_start]):
        return None
    history = rows[p.history_start:stop]
    bars = sequence516(history,cutoff)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    event = eligible516(rows516(inputs,p.context.timeframe)[p.context.target_index],inputs.as_of_utc)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if event is None or identity(bars[0]) != identity(event):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a,b in zip(bars,bars[1:])):
        return None
    return history,bars


def _shape539(history: Rows516,bars: list[CanonicalCandleV12],p: B4PullbackPlan539,
              base: B4TransitionIngredient538,witness: CanonicalCandleV12) -> B4PullbackIngredient539:
    cutoff = witness.verified_at_utc
    bottom = base.private_prior_bottom
    if cutoff is None or bottom is None:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"PULLBACK_BOUNDARIES_MISSING",base)
    hi,high,state = _first539(history,p,StructureSide.HIGH,p.left_count,p.high_index+1,cutoff)
    if high is None:
        return B4PullbackIngredient539(state,"FIRST_POST_EVENT_HIGH_UNRESOLVED",base)
    li,low,state = _first539(history,p,StructureSide.LOW,p.high_index+1,p.low_index+1,cutoff)
    if low is None:
        return B4PullbackIngredient539(state,"FIRST_POST_EVENT_LOW_UNRESOLVED",base)
    if hi != p.high_index or li != p.low_index:
        return B4PullbackIngredient539(RangeState385.NONMATCH,"EARLIER_SUPPLIED_PIVOT_EXISTS",base)
    if high.witness_known_at_utc is None or high.witness_known_at_utc > bars[p.low_index].market_bar_key.bar_start_utc:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"HIGH_NOT_KNOWN_BEFORE_LOW",base)
    if low.pivot_price is None or high.pivot_price is None or low.witness_known_at_utc is None:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"PULLBACK_WITNESS_MISSING",base)
    if any(b.low <= bottom for b in bars) or low.pivot_price >= high.pivot_price:
        return B4PullbackIngredient539(RangeState385.NONMATCH,"PRIOR_BOTTOM_NOT_PRESERVED",base)
    return B4PullbackIngredient539(RangeState385.MATCH,"FIRST_SUPPLIED_POST_EVENT_PULLBACK_CANDIDATE_ONLY",
        base,bottom,high.pivot_price,low.pivot_price,base.private_event_id,low.witness_known_at_utc)


def _pullback539(inputs: BaselineResolvedInputs,p: B4PullbackPlan539,
                 base: B4TransitionIngredient538) -> B4PullbackIngredient539:
    if base.state is not RangeState385.MATCH:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"TRANSITION_NOT_MATCHED",base)
    rows = rows516(inputs,Timeframe.M15)
    index = p.history_start+p.low_index+p.right_count
    if index >= len(rows):
        return B4PullbackIngredient539(RangeState385.MISSING,"PULLBACK_WITNESS_MISSING",base)
    witness = eligible516(rows[index],inputs.as_of_utc)
    if witness is None:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"PULLBACK_WITNESS_UNQUALIFIED",base)
    path = _path539(inputs,p,witness)
    if path is None:
        return B4PullbackIngredient539(RangeState385.BLOCKED,"PULLBACK_PATH_NOT_CAUSAL_OR_FIRST_SUPPLIED",base)
    history,bars = path
    return _shape539(history,bars,p,base,witness)


def inspect_b4_pullback539_preview(inputs: BaselineResolvedInputs,*,strategy: Strategy,
                                   variant_id: str,plan: B4PullbackPlan539) -> RangeEnginePreview385:
    _validate539(plan)
    preview = inspect_b4_transition538_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.context)
    base = preview.assessments[0][1]
    if type(base) is not B4TransitionIngredient538:
        raise ValueError("MST_539_EXACT_PRIOR_PROOF")
    route = cast(_Router516,route_phase_inputs)(inputs,zone_id="B4",strategy=strategy,variant_id=variant_id,phase="R_C")
    return RangeEnginePreview385(preview.assessments+((route,_pullback539(inputs,plan,base)),))

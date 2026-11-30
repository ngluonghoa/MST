"""§538 B4 prior falling geometry and closed historical bullish transition candidate."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import B2PivotPolicy516, Rows516, eligible516, pivot516, rows516, sequence516, _Router516
from .causal_structure_geometry import StructureSide, TiePolicy, _source_identity
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4TransitionPlan538:
    timeframe: Timeframe
    history_start: int
    target_index: int
    high_indices: tuple[int, int]
    low_indices: tuple[int, int]
    left_count: int
    right_count: int
    tie_policy: TiePolicy
    atr_start: int
    atr_stop: int
    candidate_epsilon: Decimal | None
    event_id: str
    revision_digest: str
    bar_start_utc: datetime
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B4TransitionIngredient538:
    state: RangeState385
    reason: str
    private_prior_bottom: Decimal | None = None
    private_prior_lh: Decimal | None = None
    private_event_id: str | None = None
    private_event_revision: str | None = None
    private_event_start: datetime | None = None
    private_event_known: datetime | None = None


class _ATR538(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4TransitionPlan538,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate538(p: B4TransitionPlan538) -> None:
    if type(p) is not B4TransitionPlan538 or type(p.timeframe) is not Timeframe:
        raise ValueError("MST_538_EXACT_PLAN")
    if p.timeframe not in (Timeframe.D1, Timeframe.H1):
        raise ValueError("MST_538_EXPLICIT_FRAME")
    if any(type(i) is not int for i in (p.history_start,p.target_index,p.atr_start,p.atr_stop)):
        raise ValueError("MST_538_EXACT_INDICES")
    if not 0 <= p.history_start < p.target_index-1 < 511 or not 0 <= p.atr_start < p.atr_stop <= 512:
        raise ValueError("MST_538_BOUNDED_WINDOW")
    if p.atr_stop-p.atr_start < 15:
        raise ValueError("MST_538_ATR_WARMUP")
    if not 1 <= p.left_count <= 40 or not 1 <= p.right_count <= 40:
        raise ValueError("MST_538_PIVOT_COUNTS")
    if any(type(i) is not int for i in (p.left_count,p.right_count)) or type(p.tie_policy) is not TiePolicy:
        raise ValueError("MST_538_PIVOT_POLICY")
    _validate_pairs538(p)


def _validate_pairs538(p: B4TransitionPlan538) -> None:
    size = p.target_index-1-p.history_start
    for pair in (p.high_indices,p.low_indices):
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError("MST_538_EXACT_PAIR")
        if any(type(i) is not int or not p.left_count <= i < size-p.right_count for i in pair):
            raise ValueError("MST_538_PIVOT_WITNESS")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_538_EXPLICIT_EPSILON")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.revision_digest)):
        raise ValueError("MST_538_EVENT_IDENTITY")
    if any(type(v) is not datetime for v in (p.bar_start_utc,p.event_known_at_utc)):
        raise ValueError("MST_538_EVENT_CLOCK")
    require_utc(p.bar_start_utc)
    require_utc(p.event_known_at_utc)


def _falling_pair538(history: Rows516, pair: tuple[int,int], policy: B2PivotPolicy516,
                     side: StructureSide, cutoff: datetime) -> tuple[Decimal | None, RangeState385]:
    i,j = pair
    if j <= i+policy.right_count:
        return None,RangeState385.NONMATCH
    first,s1 = pivot516(history,i,policy,side,cutoff)
    second,s2 = pivot516(history,j,policy,side,cutoff)
    if S1State439.BLOCKED in (s1,s2) or first.pivot_price is None or second.pivot_price is None:
        return None,RangeState385.BLOCKED
    if s1 is not S1State439.MATCH or s2 is not S1State439.MATCH:
        return None,RangeState385.NONMATCH
    if first.witness_known_at_utc is None or first.witness_known_at_utc > history[j].market_bar_key.bar_start_utc:
        return None,RangeState385.BLOCKED
    if second.pivot_price >= first.pivot_price:
        return None,RangeState385.NONMATCH
    return second.pivot_price,RangeState385.MATCH


def _falling538(history: Rows516, p: B4TransitionPlan538, cutoff: datetime) -> B4TransitionIngredient538:
    h1,h2 = p.high_indices
    l1,l2 = p.low_indices
    if not (h1 < l1 < h2 < l2 or l1 < h1 < l2 < h2):
        return B4TransitionIngredient538(RangeState385.NONMATCH,"PRIOR_PAIRS_NOT_ALTERNATING")
    policy = B2PivotPolicy516(p.left_count,p.right_count,p.tie_policy)
    high,state = _falling_pair538(history,p.high_indices,policy,StructureSide.HIGH,cutoff)
    if state is not RangeState385.MATCH:
        return B4TransitionIngredient538(state,"PRIOR_LOWER_HIGH_UNRESOLVED")
    low,state = _falling_pair538(history,p.low_indices,policy,StructureSide.LOW,cutoff)
    if state is not RangeState385.MATCH:
        return B4TransitionIngredient538(state,"PRIOR_LOWER_LOW_UNRESOLVED")
    return B4TransitionIngredient538(RangeState385.MATCH,"PRIOR_FALLING_GEOMETRY_ONLY",low,high)


def _identity538(p: B4TransitionPlan538, target: CanonicalCandleV12, cutoff: datetime) -> bool:
    return (p.bar_start_utc == target.market_bar_key.bar_start_utc
            and target.verified_at_utc is not None
            and target.verified_at_utc == p.event_known_at_utc <= cutoff
            and target.source_event_ids.count(p.event_id) == 1
            and p.revision_digest == target.observation_revision.source_revision_or_payload_digest)


def _cross538(inputs: BaselineResolvedInputs,p: B4TransitionPlan538,prior: CanonicalCandleV12,
              target: CanonicalCandleV12,base: B4TransitionIngredient538) -> B4TransitionIngredient538:
    high,bottom = base.private_prior_lh,base.private_prior_bottom
    atr = cast(_ATR538,inspect_target_d1_atr)(inputs,p,target)
    if high is None or bottom is None or atr is None or atr <= 0:
        return B4TransitionIngredient538(RangeState385.BLOCKED,"TRANSITION_GEOMETRY_OR_ATR_UNRESOLVED")
    if prior.close > high or target.close <= high or target.low <= bottom:
        state = RangeState385.NONMATCH
    elif p.candidate_epsilon is None:
        state = RangeState385.DISTANCE
    else:
        state = RangeState385.MATCH if target.close > high+p.candidate_epsilon*atr else RangeState385.NONMATCH
    return B4TransitionIngredient538(state,"CLOSED_BULLISH_TRANSITION_CANDIDATE_ONLY",
        bottom,high,p.event_id,p.revision_digest,p.bar_start_utc,p.event_known_at_utc)


def _context538(inputs: BaselineResolvedInputs,p: B4TransitionPlan538,rows: Rows516,
                target: CanonicalCandleV12) -> B4TransitionIngredient538:
    cutoff = target.market_bar_key.bar_start_utc
    prior = eligible516(rows[p.target_index-1],cutoff)
    path = sequence516(rows[p.history_start:p.target_index],cutoff)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if prior is None or not path or identity(path[0]) != identity(target):
        return B4TransitionIngredient538(RangeState385.BLOCKED,"TRANSITION_HISTORY_NOT_CAUSAL")
    history = rows[p.history_start:p.target_index-1]
    base = _falling538(history,p,prior.market_bar_key.bar_start_utc)
    if base.state is not RangeState385.MATCH:
        return base
    high,bottom = base.private_prior_lh,base.private_prior_bottom
    if high is None or bottom is None:
        return B4TransitionIngredient538(RangeState385.BLOCKED,"TRANSITION_BOUNDARIES_MISSING")
    if any(b.close > high for b in path[p.high_indices[1]+p.right_count+1:]):
        return B4TransitionIngredient538(RangeState385.NONMATCH,"EARLIER_SUPPLIED_CLOSED_CROSS")
    if any(b.low < bottom for b in path[p.low_indices[1]+1:]):
        return B4TransitionIngredient538(RangeState385.NONMATCH,"PRIOR_BOTTOM_INVALIDATED")
    return _cross538(inputs,p,prior,target,base)


def _r0538(inputs: BaselineResolvedInputs,p: B4TransitionPlan538) -> B4TransitionIngredient538:
    rows = rows516(inputs,p.timeframe)
    if p.target_index >= len(rows) or p.atr_stop > len(rows516(inputs,Timeframe.D1)):
        return B4TransitionIngredient538(RangeState385.MISSING,"TRANSITION_OR_ATR_MISSING")
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None or not _identity538(p,target,inputs.as_of_utc):
        return B4TransitionIngredient538(RangeState385.BLOCKED,"TRANSITION_IDENTITY_OR_CLOCK_UNRESOLVED")
    return _context538(inputs,p,rows,target)


def inspect_b4_transition538_preview(inputs: BaselineResolvedInputs,*,strategy: Strategy,
                                     variant_id: str,plan: B4TransitionPlan538) -> RangeEnginePreview385:
    _validate538(plan)
    if type(inputs) is not BaselineResolvedInputs or type(strategy) is not Strategy or variant_id != "B4/BASE":
        raise ValueError("MST_538_EXACT_SCOPE")
    route = cast(_Router516,route_phase_inputs)(inputs,zone_id="B4",strategy=strategy,
        variant_id=variant_id,phase="R0",selected_frame=plan.timeframe)
    return RangeEnginePreview385(((route,_r0538(inputs,plan)),))

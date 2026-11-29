"""§530 B3 later closed H1/D1 confirmation of an exact early branch."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import eligible516, history516, rows516, sequence516
from .b3_bos_up529 import B3BosUpPlan529, B3BosUpIngredient529, inspect_b3_bos_up529_preview
from .b3_false_break528 import B3FalseBreakPlan528, B3FalseBreakIngredient528, inspect_b3_false_break528_preview
from .b3_range527 import _range527
from .causal_range_candidate384 import D1RangeCandidate384
from .causal_structure_geometry import (
    GeometryState, StructureSide, TiePolicy, _cross_tf_identity, _source_identity, inspect_causal_pivot,
)
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12

Early530 = B3FalseBreakIngredient528 | B3BosUpIngredient529


@dataclass(frozen=True)
class B3ConfirmPlan530:
    prior: B3FalseBreakPlan528 | B3BosUpPlan529
    timeframe: Timeframe
    history_start: int
    target_index: int
    high_index: int
    left_count: int
    right_count: int
    tie_policy: TiePolicy
    d1_stop: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime
    candidate_epsilon: Decimal | None


@dataclass(frozen=True)
class B3ConfirmIngredient530:
    state: RangeState385
    reason: str
    private_prior: Early530
    private_range: D1RangeCandidate384 | None = None
    private_pivot: Decimal | None = None
    private_confirmation: Decimal | None = None
    private_confirmed_at: datetime | None = None
    private_event_id: str | None = None
    private_event_revision: str | None = None


class _Router530(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, zone_id: str, strategy: Strategy,
                 variant_id: str, phase: str, selected_frame: Timeframe) -> RoutedPhaseInputs: ...


def _validate_geometry530(p: B3ConfirmPlan530) -> None:
    indices = (p.history_start, p.target_index, p.high_index, p.left_count, p.right_count, p.d1_stop)
    if any(type(i) is not int for i in indices):
        raise ValueError("MST_530_EXACT_INDICES")
    if not 0 <= p.history_start < p.target_index < 512:
        raise ValueError("MST_530_EXACT_PATH")
    if not 1 <= p.left_count <= 40 or not 1 <= p.right_count <= 40 or type(p.tie_policy) is not TiePolicy:
        raise ValueError("MST_530_EXPLICIT_PIVOT_POLICY")
    if not p.left_count <= p.high_index or p.history_start+p.high_index+p.right_count >= p.target_index-1:
        raise ValueError("MST_530_DISTINCT_PIVOT_WITNESS")
    if not p.prior.context.range_slice.stop <= p.d1_stop <= 512:
        raise ValueError("MST_530_D1_PREFIX")
    if p.timeframe is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_530_D1_TARGET_PREFIX")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_530_EXPLICIT_EPSILON")


def _validate530(p: B3ConfirmPlan530, variant: str) -> None:
    if type(p) is not B3ConfirmPlan530 or type(p.prior) not in (B3FalseBreakPlan528, B3BosUpPlan529):
        raise ValueError("MST_530_EXACT_PLAN")
    expected = "B3/E_FALSE_BREAK" if type(p.prior) is B3FalseBreakPlan528 else "B3/E_BOS_UP"
    if variant != expected or type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.H1, Timeframe.D1):
        raise ValueError("MST_530_EXACT_VARIANT_AND_FRAME")
    _validate_geometry530(p)
    if any(type(v) is not str or not v.strip() for v in (p.event_id, p.event_revision)):
        raise ValueError("MST_530_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_530_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)


def _origin530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530,
               prior: Early530) -> CanonicalCandleV12 | None:
    if type(p.prior) is B3FalseBreakPlan528 and type(prior) is B3FalseBreakIngredient528:
        tf, index, known = p.prior.context.target_tf, p.prior.reclaim_index, prior.private_reclaim_known
    elif type(p.prior) is B3BosUpPlan529 and type(prior) is B3BosUpIngredient529:
        tf, index, known = Timeframe.M15, p.prior.target_index, prior.private_early_known
    else:
        return None
    rows = rows516(inputs, tf)
    if index >= len(rows):
        return None
    early = eligible516(rows[index], inputs.as_of_utc)
    if early is None or known is None or early.verified_at_utc != known:
        return None
    return early


def _path530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530,
             origin: CanonicalCandleV12, target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs, p.timeframe)
    known = origin.verified_at_utc
    if known is None or any(s.market_bar_key.bar_start_utc >= known for s in rows[:p.history_start]):
        return None
    bars = sequence516(rows[p.history_start:p.target_index], target.market_bar_key.bar_start_utc)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    same = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _source_identity)
    cross = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _cross_tf_identity)
    if same(bars[0]) != same(target) or cross(origin) != cross(target):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a, b in zip(bars, bars[1:]+[target])):
        return None
    return bars


def _lineage530(p: B3ConfirmPlan530, target: CanonicalCandleV12) -> bool:
    return (p.event_id in target.source_event_ids
            and p.event_revision == target.observation_revision.source_revision_or_payload_digest
            and p.event_known_at_utc == target.verified_at_utc
            and target.verified_at_utc is not None
            and target.verified_at_utc <= p.prior.expires_at_utc)


def _range_tail530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530,
                   r: D1RangeCandidate384, target: CanonicalCandleV12) -> RangeState385:
    start = p.prior.context.range_slice.stop
    if p.d1_stop == start:
        proof = _range527(inputs, p.prior.context, target)
        return RangeState385.MATCH if proof.state is RangeState385.MATCH and proof.private_range == r else RangeState385.BLOCKED
    tail, state = history516(rows516(inputs, Timeframe.D1), start, p.d1_stop, target)
    if tail is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(tail, target.market_bar_key.bar_start_utc)
    lo, hi = r.lower, r.upper
    if not bars or lo is None or hi is None:
        return RangeState385.BLOCKED
    return RangeState385.MATCH if all(lo <= b.close <= hi for b in bars) else RangeState385.NONMATCH


def _pivot530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530,
              bars: list[CanonicalCandleV12]) -> tuple[Decimal | None, RangeState385]:
    rows = rows516(inputs, p.timeframe)
    pivot = inspect_causal_pivot(rows[p.history_start:p.target_index-1], candidate_index=p.high_index,
        side=StructureSide.HIGH, left_count=p.left_count, right_count=p.right_count,
        tie_policy=p.tie_policy, as_of_utc=bars[-1].market_bar_key.bar_start_utc)
    if pivot.state is not GeometryState.DESCRIPTIVE_ONLY or pivot.pivot_price is None:
        return None, RangeState385.BLOCKED
    if pivot.geometric_extremum is not True:
        return None, RangeState385.NONMATCH
    return pivot.pivot_price, RangeState385.MATCH


def _shape530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530, prior: Early530,
              r: D1RangeCandidate384, bars: list[CanonicalCandleV12],
              target: CanonicalCandleV12) -> B3ConfirmIngredient530:
    lo, hi, atr = r.lower, r.upper, r.atr
    if lo is None or hi is None or atr is None or atr <= 0:
        return B3ConfirmIngredient530(RangeState385.BLOCKED, "B3_RF_RANGE_VALUES_MISSING", prior)
    if not all(lo <= x.close <= hi for x in (*bars, target)):
        return B3ConfirmIngredient530(RangeState385.NONMATCH, "B3_RF_RANGE_EXIT", prior)
    level, state = _pivot530(inputs, p, bars)
    if level is None:
        return B3ConfirmIngredient530(state, "B3_RF_PIVOT_UNRESOLVED", prior)
    if not lo < level < hi or any(b.close > level for b in bars[p.high_index+p.right_count+1:]) or target.close <= level:
        return B3ConfirmIngredient530(RangeState385.NONMATCH, "B3_RF_NO_FIRST_CLOSED_CROSS", prior)
    k = p.candidate_epsilon
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if target.close > level+k*atr else RangeState385.NONMATCH
    return B3ConfirmIngredient530(state, "B3_H1_D1_RF_CANDIDATE_ONLY", prior, r, level,
        target.close, target.verified_at_utc, p.event_id, p.event_revision)


def _confirm530(inputs: BaselineResolvedInputs, p: B3ConfirmPlan530,
                prior: Early530) -> B3ConfirmIngredient530:
    r = prior.private_range
    if prior.state is not RangeState385.MATCH or type(r) is not D1RangeCandidate384:
        return B3ConfirmIngredient530(RangeState385.BLOCKED, "B3_RE_NOT_MATCHED", prior)
    rows = rows516(inputs, p.timeframe)
    if p.target_index >= len(rows):
        return B3ConfirmIngredient530(RangeState385.MISSING, "B3_RF_TARGET_MISSING", prior)
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    origin = _origin530(inputs, p, prior)
    if target is None or origin is None or not _lineage530(p, target):
        return B3ConfirmIngredient530(RangeState385.BLOCKED, "B3_RF_EVENT_OR_CLOCK", prior)
    bars = _path530(inputs, p, origin, target)
    if bars is None:
        return B3ConfirmIngredient530(RangeState385.BLOCKED, "B3_RF_PATH_NOT_CAUSAL", prior)
    state = _range_tail530(inputs, p, r, target)
    if state is not RangeState385.MATCH:
        return B3ConfirmIngredient530(state, "B3_RF_D1_RANGE_NOT_INTACT", prior)
    return _shape530(inputs, p, prior, r, bars, target)


def inspect_b3_confirm530_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B3ConfirmPlan530) -> RangeEnginePreview385:
    _validate530(plan, variant_id)
    if type(plan.prior) is B3FalseBreakPlan528:
        preview = inspect_b3_false_break528_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    else:
        preview = inspect_b3_bos_up529_preview(inputs, strategy=strategy, variant_id=variant_id, plan=cast(B3BosUpPlan529, plan.prior))
    prior = preview.assessments[-1][1]
    if type(prior) not in (B3FalseBreakIngredient528, B3BosUpIngredient529):
        raise ValueError("MST_530_EXACT_PRIOR_PROOF")
    route = cast(_Router530, route_phase_inputs)(inputs, zone_id="B3", strategy=strategy,
        variant_id=variant_id, phase="R_F", selected_frame=plan.timeframe)
    return RangeEnginePreview385(preview.assessments+((route, _confirm530(inputs, plan, prior)),))

"""§529 B3 closed M15 BOS_UP candidate, independent of false breakdown."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import eligible516, rows516, sequence516
from .b3_range527 import B3RangePlan527, _range527, _Router527, inspect_b3_range527_preview
from .causal_range_candidate384 import D1RangeCandidate384
from .causal_structure_geometry import (
    GeometryState, StructureSide, TiePolicy, _cross_tf_identity, _source_identity, inspect_causal_pivot,
)
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeIngredient385, RangeState385
from .replay import require_utc
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B3BosUpPlan529:
    context: B3RangePlan527
    history_start: int
    target_index: int
    high_index: int
    left_count: int
    right_count: int
    tie_policy: TiePolicy
    event_id: str
    event_revision: str
    event_known_at_utc: datetime
    expires_at_utc: datetime
    candidate_epsilon: Decimal | None


@dataclass(frozen=True)
class B3BosUpIngredient529:
    state: RangeState385
    reason: str
    private_prior: RangeIngredient385
    private_range: D1RangeCandidate384 | None = None
    private_event_id: str | None = None
    private_event_revision: str | None = None
    private_early_known: datetime | None = None
    private_micro_high: Decimal | None = None


def _validate_geometry529(p: B3BosUpPlan529) -> None:
    if any(type(i) is not int for i in (p.history_start, p.target_index, p.high_index, p.left_count, p.right_count)):
        raise ValueError("MST_529_EXACT_INDICES")
    if not 0 <= p.history_start < p.target_index < 512:
        raise ValueError("MST_529_BOUNDED_PATH")
    if not 1 <= p.left_count <= 40 or not 1 <= p.right_count <= 40 or type(p.tie_policy) is not TiePolicy:
        raise ValueError("MST_529_EXPLICIT_PIVOT_POLICY")
    if not p.left_count <= p.high_index or p.history_start+p.high_index+p.right_count >= p.target_index-1:
        raise ValueError("MST_529_DISTINCT_PIVOT_WITNESS")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_529_EXPLICIT_EPSILON")


def _validate529(p: B3BosUpPlan529, variant: str) -> None:
    if type(p) is not B3BosUpPlan529 or type(p.context) is not B3RangePlan527 or variant != "B3/E_BOS_UP":
        raise ValueError("MST_529_EXACT_BOS_VARIANT")
    _validate_geometry529(p)
    if any(type(v) is not str or not v.strip() for v in (p.event_id, p.event_revision)):
        raise ValueError("MST_529_EVENT_IDENTITY")
    if any(type(v) is not datetime for v in (p.event_known_at_utc, p.expires_at_utc)):
        raise ValueError("MST_529_UTC_CLOCKS")
    require_utc(p.event_known_at_utc)
    require_utc(p.expires_at_utc)
    if p.event_known_at_utc >= p.expires_at_utc:
        raise ValueError("MST_529_EXPIRY_ORDER")


def _path529(inputs: BaselineResolvedInputs, p: B3BosUpPlan529,
             origin: CanonicalCandleV12, target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs, Timeframe.M15)
    known = origin.verified_at_utc
    if known is None or any(x.market_bar_key.bar_start_utc >= known for x in rows[:p.history_start]):
        return None
    bars = sequence516(rows[p.history_start:p.target_index], target.market_bar_key.bar_start_utc)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    same = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _source_identity)
    cross = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _cross_tf_identity)
    if same(bars[0]) != same(target) or cross(origin) != cross(target):
        return None
    for a, b in zip(bars, bars[1:]+[target]):
        if a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc:
            return None
    return bars


def _lineage529(p: B3BosUpPlan529, target: CanonicalCandleV12) -> bool:
    return (p.event_id in target.source_event_ids
            and p.event_revision == target.observation_revision.source_revision_or_payload_digest
            and p.event_known_at_utc == target.verified_at_utc
            and target.verified_at_utc is not None
            and target.verified_at_utc <= p.expires_at_utc)


def _shape529(inputs: BaselineResolvedInputs, p: B3BosUpPlan529, rc: RangeIngredient385,
              r: D1RangeCandidate384, bars: list[CanonicalCandleV12],
              target: CanonicalCandleV12) -> B3BosUpIngredient529:
    lower, upper, atr = r.lower, r.upper, r.atr
    if lower is None or upper is None or atr is None or atr <= 0:
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_RANGE_VALUES_MISSING", rc)
    if not all(lower <= x.close <= upper for x in (*bars, target)):
        return B3BosUpIngredient529(RangeState385.NONMATCH, "B3_CLOSED_RANGE_EXIT", rc)
    rows = rows516(inputs, Timeframe.M15)
    pivot = inspect_causal_pivot(rows[p.history_start:p.target_index-1], candidate_index=p.high_index,
        side=StructureSide.HIGH, left_count=p.left_count, right_count=p.right_count,
        tie_policy=p.tie_policy, as_of_utc=bars[-1].market_bar_key.bar_start_utc)
    if pivot.state is not GeometryState.DESCRIPTIVE_ONLY or pivot.pivot_price is None:
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_MICRO_HIGH_NOT_CAUSAL", rc)
    high = pivot.pivot_price
    if pivot.geometric_extremum is not True or not lower < high < upper:
        return B3BosUpIngredient529(RangeState385.NONMATCH, "B3_MICRO_HIGH_NOT_STRUCTURAL", rc)
    if any(x.close > high for x in bars[p.high_index+p.right_count+1:]) or target.close <= high:
        return B3BosUpIngredient529(RangeState385.NONMATCH, "B3_NOT_FIRST_CLOSED_BOS", rc)
    k = p.candidate_epsilon
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if target.close > high+k*atr else RangeState385.NONMATCH
    return B3BosUpIngredient529(state, "B3_M15_BOS_UP_CANDIDATE_ONLY", rc, r,
                                p.event_id, p.event_revision, target.verified_at_utc, high)


def _early529(inputs: BaselineResolvedInputs, p: B3BosUpPlan529,
              rc: RangeIngredient385) -> B3BosUpIngredient529:
    r = rc.private_range
    if rc.state is not RangeState385.MATCH or type(r) is not D1RangeCandidate384:
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_RC_NOT_MATCHED", rc)
    rows = rows516(inputs, Timeframe.M15)
    if p.target_index >= len(rows):
        return B3BosUpIngredient529(RangeState385.MISSING, "B3_BOS_TARGET_MISSING", rc)
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    origin = eligible516(rows516(inputs, p.context.target_tf)[p.context.target_index], inputs.as_of_utc)
    if target is None or origin is None or not _lineage529(p, target):
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_BOS_EVENT_OR_CLOCK", rc)
    bars = _path529(inputs, p, origin, target)
    if bars is None:
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_BOS_PATH_NOT_CAUSAL", rc)
    again = _range527(inputs, p.context, target)
    if again.state is not RangeState385.MATCH or again.private_range != r:
        return B3BosUpIngredient529(RangeState385.BLOCKED, "B3_FROZEN_RANGE_UNRESOLVED", rc)
    return _shape529(inputs, p, rc, r, bars, target)


def inspect_b3_bos_up529_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B3BosUpPlan529) -> RangeEnginePreview385:
    _validate529(plan, variant_id)
    preview = inspect_b3_range527_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.context)
    route = cast(_Router527, route_phase_inputs)(inputs, zone_id="B3", strategy=strategy,
                                                 variant_id=variant_id, phase="R_E")
    return RangeEnginePreview385(preview.assessments+((route, _early529(inputs, plan, preview.assessments[-1][1])),))

"""§527 B3 causal D1 range and lower-boundary candidate only."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol, cast

from .b2_context516 import eligible516, history516, rows516
from .causal_range_candidate384 import D1RangeCandidate384, inspect_d1_range_candidate
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeSlice385, RangeEnginePreview385, RangeIngredient385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import ResolvedBarSnapshotV12, CanonicalCandleV12


@dataclass(frozen=True)
class B3RangePlan527:
    range_slice: RangeSlice385
    target_tf: Timeframe
    target_index: int
    candidate_k_near: Decimal | None


class _Range527(Protocol):
    def __call__(self, history: tuple[ResolvedBarSnapshotV12, ...], **kwargs: object) -> D1RangeCandidate384: ...


class _Router527(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, zone_id: str, strategy: Strategy,
                 variant_id: str, phase: str) -> RoutedPhaseInputs: ...


def _validate527(p: B3RangePlan527) -> None:
    if type(p) is not B3RangePlan527 or type(p.range_slice) is not RangeSlice385:
        raise ValueError("MST_527_EXACT_RANGE_PLAN")
    w = p.range_slice
    if type(w.start) is not int or type(w.stop) is not int or not 0 <= w.start < w.stop <= 512:
        raise ValueError("MST_527_BOUNDED_RANGE_WINDOW")
    if type(p.target_tf) is not Timeframe or p.target_tf not in (Timeframe.H1, Timeframe.M15):
        raise ValueError("MST_527_EXPLICIT_DIAGNOSTIC_FRAME")
    if type(p.target_index) is not int or not 0 <= p.target_index < 512:
        raise ValueError("MST_527_EXACT_TARGET")
    k = p.candidate_k_near
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_527_EXPLICIT_NEAR_THRESHOLD")


def _range527(inputs: BaselineResolvedInputs, p: B3RangePlan527,
              target: CanonicalCandleV12) -> RangeIngredient385:
    w = p.range_slice
    rows, state = history516(rows516(inputs, Timeframe.D1), w.start, w.stop, target)
    if rows is None:
        return RangeIngredient385(RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED,
                                  "B3_RANGE_HISTORY_NOT_CAUSALLY_AVAILABLE")
    if not 15 <= len(rows) <= 50:
        return RangeIngredient385(RangeState385.NONMATCH, "B3_CANDIDATE_RANGE_LENGTH")
    r = cast(_Range527, inspect_d1_range_candidate)(rows, high_indices=w.high_indices, low_indices=w.low_indices,
        left_count=w.left_count, right_count=w.right_count, tie_policy=w.tie_policy, atr_stop=w.atr_stop,
        candidate_k_touch=w.candidate_k_touch, candidate_k_min_width=w.candidate_k_min_width,
        as_of_utc=target.market_bar_key.bar_start_utc)
    if r.reason != "BOUNDARY_GEOMETRY_ONLY" or r.atr is None or r.atr <= 0:
        return RangeIngredient385(RangeState385.BLOCKED, "B3_CAUSAL_RANGE_UNRESOLVED", r)
    match = (r.upper_touch == r.lower_touch == "NEAR_ONLY"
             and r.width_state == "MEETS_CANDIDATE_MINIMUM"
             and r.close_state == "SUPPLIED_CLOSES_INSIDE_ONLY")
    return RangeIngredient385(RangeState385.MATCH if match else RangeState385.NONMATCH,
                              "B3_D1_RANGE_CANDIDATE_ONLY", r)


def _near527(base: RangeIngredient385, target: CanonicalCandleV12,
             k: Decimal | None) -> RangeIngredient385:
    r = base.private_range
    if base.state is not RangeState385.MATCH or type(r) is not D1RangeCandidate384:
        return RangeIngredient385(RangeState385.BLOCKED, "B3_PRIOR_RANGE_NOT_MATCHED")
    if r.lower is None or r.upper is None or r.atr is None:
        return RangeIngredient385(RangeState385.BLOCKED, "B3_MANDATORY_RANGE_VALUES_MISSING")
    distance = abs(target.close-r.lower)
    if not r.lower <= target.close <= r.upper:
        return RangeIngredient385(RangeState385.NONMATCH, "B3_CANDIDATE_OUTSIDE_RANGE", r, distance, False)
    if k is None:
        return RangeIngredient385(RangeState385.DISTANCE, "B3_NEAR_THRESHOLD_UNCALIBRATED", r, distance)
    near = distance <= k*r.atr
    return RangeIngredient385(RangeState385.MATCH if near else RangeState385.NONMATCH,
                              "B3_LOWER_BOUNDARY_NEAR_CANDIDATE_ONLY", r, distance, near)


def _inspect527(inputs: BaselineResolvedInputs, p: B3RangePlan527) -> tuple[RangeIngredient385, RangeIngredient385]:
    rows = rows516(inputs, p.target_tf)
    if p.target_index >= len(rows):
        missing = RangeIngredient385(RangeState385.MISSING, "B3_EXACT_TARGET_MISSING")
        return missing, missing
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    if target is None:
        blocked = RangeIngredient385(RangeState385.BLOCKED, "B3_EXACT_TARGET_NOT_CAUSAL")
        return blocked, blocked
    base = _range527(inputs, p, target)
    return base, _near527(base, target, p.candidate_k_near)


def inspect_b3_range527_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B3RangePlan527) -> RangeEnginePreview385:
    if (type(inputs) is not BaselineResolvedInputs or type(strategy) is not Strategy
            or variant_id not in ("B3/E_FALSE_BREAK", "B3/E_BOS_UP")):
        raise ValueError("MST_527_EXACT_B3_SCOPE")
    _validate527(plan)
    base, near = _inspect527(inputs, plan)
    route = cast(_Router527, route_phase_inputs)
    return RangeEnginePreview385(((route(inputs, zone_id="B3", strategy=strategy,
                                        variant_id=variant_id, phase="R0"), base),
                                  (route(inputs, zone_id="B3", strategy=strategy,
                                         variant_id=variant_id, phase="R_C"), near)))

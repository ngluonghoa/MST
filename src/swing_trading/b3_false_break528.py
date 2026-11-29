"""§528 B3 closed false breakdown/reclaim candidate with exact event lineage."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import eligible516, rows516, sequence516
from .b3_range527 import B3RangePlan527, _range527, _Router527, inspect_b3_range527_preview
from .causal_range_candidate384 import D1RangeCandidate384
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeIngredient385, RangeState385
from .replay import require_utc
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B3FalseBreakPlan528:
    context: B3RangePlan527
    breach_index: int
    reclaim_index: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime
    expires_at_utc: datetime
    candidate_epsilon: Decimal | None


@dataclass(frozen=True)
class B3FalseBreakIngredient528:
    state: RangeState385
    reason: str
    private_prior: RangeIngredient385
    private_range: D1RangeCandidate384 | None = None
    private_event_id: str | None = None
    private_event_revision: str | None = None
    private_reclaim_known: datetime | None = None
    private_reclaim_distance: Decimal | None = None


def _validate528(p: B3FalseBreakPlan528, variant: str) -> None:
    if type(p) is not B3FalseBreakPlan528 or type(p.context) is not B3RangePlan527 or variant != "B3/E_FALSE_BREAK":
        raise ValueError("MST_528_EXACT_FALSE_BREAK_VARIANT")
    if any(type(i) is not int for i in (p.context.target_index, p.breach_index, p.reclaim_index)):
        raise ValueError("MST_528_EXACT_INDICES")
    if not 0 <= p.context.target_index < p.breach_index < p.reclaim_index < 512:
        raise ValueError("MST_528_ORDERED_WINDOW")
    if any(type(v) is not str or not v.strip() for v in (p.event_id, p.event_revision)):
        raise ValueError("MST_528_EVENT_IDENTITY")
    if any(type(v) is not datetime for v in (p.event_known_at_utc, p.expires_at_utc)):
        raise ValueError("MST_528_UTC_CLOCKS")
    require_utc(p.event_known_at_utc)
    require_utc(p.expires_at_utc)
    if p.event_known_at_utc >= p.expires_at_utc:
        raise ValueError("MST_528_EXPIRY_ORDER")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_528_EXPLICIT_EPSILON")


def _path528(inputs: BaselineResolvedInputs, p: B3FalseBreakPlan528,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs, p.context.target_tf)
    bars = sequence516(rows[p.context.target_index:p.reclaim_index], target.market_bar_key.bar_start_utc)
    identity = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _source_identity)
    if not bars or identity(bars[0]) != identity(target):
        return None
    for previous, later in zip(bars, bars[1:] + [target]):
        if previous.verified_at_utc is None or previous.verified_at_utc > later.market_bar_key.bar_start_utc:
            return None
    return bars


def _lineage528(p: B3FalseBreakPlan528, breach: CanonicalCandleV12,
                target: CanonicalCandleV12) -> bool:
    return (p.event_id in breach.source_event_ids
            and p.event_revision == breach.observation_revision.source_revision_or_payload_digest
            and p.event_known_at_utc == breach.verified_at_utc
            and target.verified_at_utc is not None
            and target.verified_at_utc <= p.expires_at_utc)


def _range_intact528(inputs: BaselineResolvedInputs, p: B3FalseBreakPlan528,
                     r: D1RangeCandidate384, *targets: CanonicalCandleV12) -> bool:
    for target in targets:
        proof = _range527(inputs, p.context, target)
        if proof.state is not RangeState385.MATCH or proof.private_range != r:
            return False
    return True


def _geometry528(p: B3FalseBreakPlan528, rc: RangeIngredient385, r: D1RangeCandidate384,
                 bars: list[CanonicalCandleV12], target: CanonicalCandleV12) -> B3FalseBreakIngredient528:
    lower, upper, atr = r.lower, r.upper, r.atr
    if lower is None or upper is None or atr is None or atr <= 0:
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_RANGE_VALUES_MISSING", rc)
    i = p.breach_index-p.context.target_index
    if not all(lower <= x.close <= upper for x in bars[:i]):
        return B3FalseBreakIngredient528(RangeState385.NONMATCH, "B3_PRIOR_RANGE_EXIT", rc)
    if not all(x.close < lower for x in bars[i:]) or not lower < target.close <= upper:
        return B3FalseBreakIngredient528(RangeState385.NONMATCH, "B3_NOT_FIRST_CLOSED_RECLAIM", rc)
    distance = target.close-lower
    k = p.candidate_epsilon
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if distance > k*atr else RangeState385.NONMATCH
    return B3FalseBreakIngredient528(state, "B3_CLOSED_FALSE_BREAK_RECLAIM_CANDIDATE_ONLY",
                                     rc, r, p.event_id, p.event_revision, target.verified_at_utc, distance)


def _early528(inputs: BaselineResolvedInputs, p: B3FalseBreakPlan528,
              rc: RangeIngredient385) -> B3FalseBreakIngredient528:
    r = rc.private_range
    if rc.state is not RangeState385.MATCH or type(r) is not D1RangeCandidate384:
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_RC_NOT_MATCHED", rc)
    rows = rows516(inputs, p.context.target_tf)
    if p.reclaim_index >= len(rows):
        return B3FalseBreakIngredient528(RangeState385.MISSING, "B3_RECLAIM_BAR_MISSING", rc)
    target = eligible516(rows[p.reclaim_index], inputs.as_of_utc)
    if target is None:
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_RECLAIM_NOT_CAUSAL", rc)
    bars = _path528(inputs, p, target)
    if bars is None:
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_RECLAIM_PATH_NOT_CAUSAL", rc)
    breach = bars[p.breach_index-p.context.target_index]
    if not _lineage528(p, breach, target):
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_EVENT_LINEAGE_OR_CLOCK", rc)
    if not _range_intact528(inputs, p, r, breach, target):
        return B3FalseBreakIngredient528(RangeState385.BLOCKED, "B3_FROZEN_RANGE_UNRESOLVED", rc)
    return _geometry528(p, rc, r, bars, target)


def inspect_b3_false_break528_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                      variant_id: str, plan: B3FalseBreakPlan528) -> RangeEnginePreview385:
    _validate528(plan, variant_id)
    preview = inspect_b3_range527_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.context)
    route = cast(_Router527, route_phase_inputs)(inputs, zone_id="B3", strategy=strategy,
                                                 variant_id=variant_id, phase="R_E")
    return RangeEnginePreview385(preview.assessments+((route, _early528(inputs, plan, preview.assessments[-1][1])),))

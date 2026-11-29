"""§517 B2 causal pullback near the explicit support; candidate only."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import (
    B2ContextPlan516, B2ContextIngredient516, B2Preview516,
    eligible516, rows516, sequence516, route516, inspect_b2_context516_preview,
)
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2PullbackPlan517:
    prior: B2ContextPlan516
    target_index: int
    atr_start: int
    atr_stop: int
    candidate_k_near: Decimal | None


@dataclass(frozen=True)
class B2PullbackIngredient517:
    state: S1State439
    reason: str
    private_context: B2ContextIngredient516
    private_atr: Decimal | None = None
    private_distance: Decimal | None = None


class _ATR517(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B2PullbackPlan517,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate517(p: B2PullbackPlan517) -> None:
    if type(p) is not B2PullbackPlan517 or type(p.prior) is not B2ContextPlan516:
        raise ValueError("MST_517_EXACT_PULLBACK_PLAN")
    if any(type(i) is not int for i in (p.target_index, p.atr_start, p.atr_stop)):
        raise ValueError("MST_517_EXACT_INDICES")
    if not p.prior.anchor_index < p.target_index < 512 or not 0 <= p.atr_start < p.atr_stop <= 512:
        raise ValueError("MST_517_EXPLICIT_WINDOWS")
    if p.atr_stop-p.atr_start < 15:
        raise ValueError("MST_517_ATR_MINIMUM")
    k = p.candidate_k_near
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_517_EXPLICIT_THRESHOLD")


def _path517(inputs: BaselineResolvedInputs, p: B2PullbackPlan517,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs, Timeframe.M15)
    bars = sequence516(rows[p.prior.anchor_index:p.target_index], target.market_bar_key.bar_start_utc)
    if not bars:
        return None
    identity = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _source_identity)
    if identity(bars[0]) != identity(target):
        return None
    return bars


def _shape517(p: B2PullbackPlan517, context: B2ContextIngredient516,
              target: CanonicalCandleV12, path: list[CanonicalCandleV12],
              atr: Decimal) -> B2PullbackIngredient517:
    support, floor = context.private_support, context.private_d1_hl
    if support is None or floor is None:
        return B2PullbackIngredient517(S1State439.BLOCKED, "SUPPORT_OR_D1_FLOOR_MISSING", context)
    distance = abs(target.low-support)
    if any(b.close < support or b.low < floor for b in path+[target]) or target.close >= path[0].close:
        state = S1State439.NONMATCH
    elif p.candidate_k_near is None:
        state = S1State439.DISTANCE
    else:
        state = S1State439.MATCH if distance <= p.candidate_k_near*atr else S1State439.NONMATCH
    return B2PullbackIngredient517(state, "M15_PULLBACK_NEAR_SUPPORT_CANDIDATE_ONLY", context, atr, distance)


def _pullback517(inputs: BaselineResolvedInputs, p: B2PullbackPlan517,
                 context: B2ContextIngredient516) -> B2PullbackIngredient517:
    if context.state is not S1State439.MATCH:
        return B2PullbackIngredient517(S1State439.BLOCKED, "B2_R0_NOT_MATCHED", context)
    rows = rows516(inputs, Timeframe.M15)
    if p.target_index >= len(rows):
        return B2PullbackIngredient517(S1State439.MISSING, "PULLBACK_TARGET_MISSING", context)
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    if target is None:
        return B2PullbackIngredient517(S1State439.BLOCKED, "PULLBACK_TARGET_NOT_CAUSAL", context)
    path = _path517(inputs, p, target)
    if path is None:
        return B2PullbackIngredient517(S1State439.BLOCKED, "PULLBACK_PATH_NOT_CAUSAL", context)
    atr = cast(_ATR517, inspect_target_d1_atr)(inputs, p, target)
    if atr is None or atr <= 0:
        return B2PullbackIngredient517(S1State439.BLOCKED, "PULLBACK_ATR_UNRESOLVED", context)
    return _shape517(p, context, target, path, atr)


def inspect_b2_pullback517_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                   variant_id: str, plan: B2PullbackPlan517) -> B2Preview516:
    _validate517(plan)
    previous = inspect_b2_context516_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    proof = previous.assessments[0][1]
    if type(proof) is not B2ContextIngredient516:
        raise ValueError("MST_517_EXACT_CONTEXT_PROOF")
    route = route516(inputs, strategy, "R_C")
    return B2Preview516(previous.assessments+((route, _pullback517(inputs, plan, proof)),))

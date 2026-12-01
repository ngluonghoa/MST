"""§550 B5 exact former-pivot retest with observed-session candidate window."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b2_context516 import eligible516, rows516, sequence516, _Router516
from .b5_breakout549 import B5BreakoutPlan549, B5BreakoutIngredient549, inspect_b5_breakout549_preview
from .causal_structure_geometry import _cross_tf_identity
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s7_breakdown486 import _sessions487
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5RetestPlan550:
    prior: B5BreakoutPlan549
    history_start: int
    target_index: int
    atr_start: int
    atr_stop: int
    policy_version: str
    policy_known_at_utc: datetime
    candidate_max_sessions: int | None
    candidate_near_atr: Decimal | None


@dataclass(frozen=True)
class B5RetestIngredient550:
    state: RangeState385
    reason: str
    private_prior: B5BreakoutIngredient549
    private_pivot: Decimal | None = None
    private_sessions: int | None = None
    private_distance_atr: Decimal | None = None
    private_close_distance_atr: Decimal | None = None
    private_target: CanonicalCandleV12 | None = None


class _ATR550(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B5RetestPlan550,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _policy550(p: B5RetestPlan550) -> None:
    if type(p.policy_version) is not str or not p.policy_version.strip():
        raise ValueError("MST_550_EXPLICIT_WINDOW_POLICY")
    if type(p.policy_known_at_utc) is not datetime or p.policy_known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_550_POLICY_CLOCK")
    if p.policy_known_at_utc > p.prior.origin.bar_start_utc:
        raise ValueError("MST_550_POLICY_KNOWN_TOO_LATE")
    n,k = p.candidate_max_sessions,p.candidate_near_atr
    if n is not None and (type(n) is not int or not 1 <= n <= 15):
        raise ValueError("MST_550_EXPLICIT_SESSION_WINDOW")
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_550_EXPLICIT_NEAR_THRESHOLD")


def _validate550(p: B5RetestPlan550) -> None:
    if type(p) is not B5RetestPlan550 or type(p.prior) is not B5BreakoutPlan549:
        raise ValueError("MST_550_EXACT_ORIGIN")
    if any(type(i) is not int for i in (p.history_start,p.target_index,p.atr_start,p.atr_stop)):
        raise ValueError("MST_550_EXACT_INDICES")
    if not 0 <= p.history_start <= p.target_index < 512 or not 0 <= p.atr_start < p.atr_stop <= 512:
        raise ValueError("MST_550_BOUNDED_WINDOWS")
    if p.atr_stop-p.atr_start < 15:
        raise ValueError("MST_550_ATR_WARMUP")
    _policy550(p)


def _path550(inputs: BaselineResolvedInputs, p: B5RetestPlan550,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs,Timeframe.M15)
    o = p.prior.origin
    known = o.event_known_at_utc
    cutoff = target.verified_at_utc
    if cutoff is None or any(s.market_bar_key.bar_start_utc >= known for s in rows[:p.history_start]):
        return None
    path = sequence516(rows[p.history_start:p.target_index+1],cutoff)
    if not path or path[0].market_bar_key.bar_start_utc < known:
        return None
    origin = eligible516(rows516(inputs,o.timeframe)[o.target_index],inputs.as_of_utc)
    cross = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if origin is None or cross(path[0]) != cross(origin):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a,b in zip(path,path[1:])):
        return None
    return path


def _shape550(p: B5RetestPlan550, base: B5BreakoutIngredient549,
              path: list[CanonicalCandleV12], target: CanonicalCandleV12,
              atr: Decimal, sessions: int) -> B5RetestIngredient550:
    pivot = base.private_origin.private_pivot
    if pivot is None:
        return B5RetestIngredient550(RangeState385.BLOCKED,"RETEST_EXACT_PIVOT_MISSING",base)
    if any(b.close <= pivot for b in path[:-1]):
        return B5RetestIngredient550(RangeState385.NONMATCH,"RETEST_NOT_FROM_ABOVE",base)
    with localcontext() as ctx:
        ctx.prec = 50
        distance = max(target.low-pivot,Decimal(0),pivot-target.high)/atr
        close_distance = abs(target.close-pivot)/atr
    n,k = p.candidate_max_sessions,p.candidate_near_atr
    if n is not None and sessions > n:
        state = RangeState385.NONMATCH
    elif n is None or k is None:
        state = RangeState385.DISTANCE
    else:
        state = RangeState385.MATCH if distance <= k else RangeState385.NONMATCH
    return B5RetestIngredient550(state,"OBSERVED_SESSION_EXACT_PIVOT_CANDIDATE_ONLY",
        base,pivot,sessions,distance,close_distance,target)


def _retest550(inputs: BaselineResolvedInputs, p: B5RetestPlan550,
               base: B5BreakoutIngredient549) -> B5RetestIngredient550:
    if base.state is not RangeState385.MATCH:
        return B5RetestIngredient550(RangeState385.BLOCKED,"BREAKOUT_NOT_MATCHED",base)
    rows = rows516(inputs,Timeframe.M15)
    if p.target_index >= len(rows) or p.atr_stop > len(rows516(inputs,Timeframe.D1)):
        return B5RetestIngredient550(RangeState385.MISSING,"RETEST_OR_ATR_MISSING",base)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None:
        return B5RetestIngredient550(RangeState385.BLOCKED,"RETEST_TARGET_UNQUALIFIED",base)
    path = _path550(inputs,p,target)
    if path is None:
        return B5RetestIngredient550(RangeState385.BLOCKED,"RETEST_PATH_NOT_CAUSAL",base)
    n = cast(Callable[[list[CanonicalCandleV12]],int | None],_sessions487)(path)
    atr = cast(_ATR550,inspect_target_d1_atr)(inputs,p,target)
    if n is None or atr is None or atr <= 0:
        return B5RetestIngredient550(RangeState385.BLOCKED,"RETEST_SESSIONS_OR_ATR_UNRESOLVED",base)
    return _shape550(p,base,path,target,atr,n)


def inspect_b5_retest550_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B5RetestPlan550) -> RangeEnginePreview385:
    _validate550(plan)
    preview = inspect_b5_breakout549_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    base = preview.assessments[0][1]
    if type(base) is not B5BreakoutIngredient549:
        raise ValueError("MST_550_EXACT_ORIGIN_PROOF")
    route = cast(_Router516,route_phase_inputs)(inputs,zone_id="B5",strategy=strategy,variant_id=variant_id,phase="R_C")
    return RangeEnginePreview385(preview.assessments+((route,_retest550(inputs,plan,base)),))

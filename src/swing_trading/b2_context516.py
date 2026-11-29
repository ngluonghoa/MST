"""§516 B2 causal D1 rising structure and explicit H1/D1 support candidate."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, Protocol, cast

from .causal_structure_geometry import (
    GeometryState, PivotGeometry, StructureSide, TiePolicy,
    _eligible, _sequence, _cross_tf_identity, inspect_causal_pivot,
)
from .contracts import DecisionStatus, Strategy
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12, ResolvedBarSnapshotV12

Rows516 = tuple[ResolvedBarSnapshotV12, ...]


@dataclass(frozen=True)
class B2PivotPolicy516:
    left_count: int
    right_count: int
    tie_policy: TiePolicy


@dataclass(frozen=True)
class B2TrendWindow516:
    start: int
    stop: int
    high_indices: tuple[int, int]
    low_indices: tuple[int, int]
    policy: B2PivotPolicy516


@dataclass(frozen=True)
class B2SupportWindow516:
    timeframe: Timeframe
    start: int
    stop: int
    pivot_index: int
    policy: B2PivotPolicy516


@dataclass(frozen=True)
class B2ContextPlan516:
    anchor_index: int
    trend: B2TrendWindow516
    support: B2SupportWindow516


@dataclass(frozen=True)
class B2ContextIngredient516:
    state: S1State439
    reason: str
    private_d1_hh: Decimal | None = None
    private_d1_hl: Decimal | None = None
    private_support: Decimal | None = None


class B2PhaseProof516(Protocol):
    @property
    def state(self) -> S1State439: ...


@dataclass(frozen=True)
class B2Preview516:
    assessments: tuple[tuple[RoutedPhaseInputs, B2PhaseProof516], ...]

    @property
    def status(self) -> DecisionStatus:
        return DecisionStatus.UNVERIFIED

    @property
    def action_eligible(self) -> bool:
        return False


class _Eligible516(Protocol):
    def __call__(self, snap: ResolvedBarSnapshotV12, *, cutoff: datetime) -> CanonicalCandleV12 | None: ...


class _Sequence516(Protocol):
    def __call__(self, history: Rows516, *, cutoff: datetime) -> tuple[list[CanonicalCandleV12] | None, str]: ...


class _Router516(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, zone_id: str, strategy: Strategy,
                 variant_id: str, phase: str, selected_frame: Timeframe | None = None) -> RoutedPhaseInputs: ...


def rows516(inputs: BaselineResolvedInputs, tf: Timeframe) -> Rows516:
    for frame, rows in inputs.buckets:
        if frame is tf:
            return rows
    raise ValueError("MST_516_EXACT_TIMEFRAME")


def eligible516(row: ResolvedBarSnapshotV12, cutoff: datetime) -> CanonicalCandleV12 | None:
    return cast(_Eligible516, _eligible)(row, cutoff=cutoff)


def sequence516(rows: Rows516, cutoff: datetime) -> list[CanonicalCandleV12] | None:
    return cast(_Sequence516, _sequence)(rows, cutoff=cutoff)[0]


def route516(inputs: BaselineResolvedInputs, strategy: Strategy, phase: str,
             selected_frame: Timeframe | None = None) -> RoutedPhaseInputs:
    return cast(_Router516, route_phase_inputs)(inputs, zone_id="B2", strategy=strategy,
        variant_id="B2/BASE", phase=phase, selected_frame=selected_frame)


def _policy516(p: B2PivotPolicy516) -> None:
    if type(p) is not B2PivotPolicy516 or type(p.tie_policy) is not TiePolicy:
        raise ValueError("MST_516_EXPLICIT_PIVOT_POLICY")
    if any(type(n) is not int or not 1 <= n <= 40 for n in (p.left_count, p.right_count)):
        raise ValueError("MST_516_EXACT_PIVOT_COUNTS")


def _window516(start: int, stop: int) -> None:
    if type(start) is not int or type(stop) is not int or not 0 <= start < stop <= 512:
        raise ValueError("MST_516_BOUNDED_HISTORY")


def _index516(i: int, size: int) -> None:
    if type(i) is not int or not 0 <= i < size:
        raise ValueError("MST_516_EXACT_INDEX")


def validate_trend516(p: B2TrendWindow516) -> None:
    if type(p) is not B2TrendWindow516:
        raise ValueError("MST_516_EXACT_TREND")
    _window516(p.start, p.stop)
    _policy516(p.policy)
    for pair in (p.high_indices, p.low_indices):
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError("MST_516_EXACT_PAIR")
        for index in pair:
            _index516(index, p.stop-p.start)


def _validate516(p: B2ContextPlan516) -> None:
    if type(p) is not B2ContextPlan516 or type(p.support) is not B2SupportWindow516:
        raise ValueError("MST_516_EXACT_CONTEXT")
    _index516(p.anchor_index, 512)
    validate_trend516(p.trend)
    s = p.support
    if type(s.timeframe) is not Timeframe or s.timeframe not in (Timeframe.D1, Timeframe.H1):
        raise ValueError("MST_516_EXPLICIT_SUPPORT_FRAME")
    _window516(s.start, s.stop)
    _policy516(s.policy)
    _index516(s.pivot_index, s.stop-s.start)


def _tail516(rows: Rows516, cutoff: datetime) -> bool:
    return any((s.selected is None and s.market_bar_key.bar_start_utc < cutoff)
               or (s.selected is not None and s.selected.bar_end_utc <= cutoff) for s in rows)


def history516(rows: Rows516, start: int, stop: int,
               anchor: CanonicalCandleV12) -> tuple[Rows516 | None, S1State439]:
    if len(rows) < stop:
        return None, S1State439.MISSING
    cutoff = anchor.market_bar_key.bar_start_utc
    history = rows[start:stop]
    bars = sequence516(history, cutoff)
    identity = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _cross_tf_identity)
    if not bars or identity(bars[0]) != identity(anchor) or _tail516(rows[stop:], cutoff):
        return None, S1State439.BLOCKED
    return history, S1State439.MATCH


def pivot516(history: Rows516, index: int, policy: B2PivotPolicy516,
             side: StructureSide, cutoff: datetime) -> tuple[PivotGeometry, S1State439]:
    p = inspect_causal_pivot(history, candidate_index=index, left_count=policy.left_count,
        right_count=policy.right_count, tie_policy=policy.tie_policy, side=side, as_of_utc=cutoff)
    if p.state is not GeometryState.DESCRIPTIVE_ONLY:
        return p, S1State439.BLOCKED
    return p, S1State439.MATCH if p.geometric_extremum is True else S1State439.NONMATCH


def rising_pair516(history: Rows516, indices: tuple[int, int], policy: B2PivotPolicy516,
                   side: StructureSide, cutoff: datetime) -> tuple[Decimal | None, S1State439]:
    i, j = indices
    if j <= i + policy.right_count:
        return None, S1State439.NONMATCH
    first, state = pivot516(history, i, policy, side, cutoff)
    if state is not S1State439.MATCH:
        return None, state
    second, state = pivot516(history, j, policy, side, cutoff)
    if state is not S1State439.MATCH:
        return None, state
    if first.witness_known_at_utc is None or first.witness_known_at_utc > history[j].market_bar_key.bar_start_utc:
        return None, S1State439.BLOCKED
    if first.pivot_price is None or second.pivot_price is None:
        return None, S1State439.BLOCKED
    if second.pivot_price <= first.pivot_price:
        return None, S1State439.NONMATCH
    return second.pivot_price, S1State439.MATCH


def trend516(history: Rows516, p: B2TrendWindow516, cutoff: datetime) -> B2ContextIngredient516:
    h1, h2 = p.high_indices
    l1, l2 = p.low_indices
    if not (h1 < l1 < h2 < l2 or l1 < h1 < l2 < h2):
        return B2ContextIngredient516(S1State439.NONMATCH, "D1_PIVOTS_NOT_ALTERNATING")
    hh, state = rising_pair516(history, p.high_indices, p.policy, StructureSide.HIGH, cutoff)
    if state is not S1State439.MATCH:
        return B2ContextIngredient516(state, "D1_HIGHER_HIGH_NOT_ESTABLISHED")
    hl, state = rising_pair516(history, p.low_indices, p.policy, StructureSide.LOW, cutoff)
    if state is not S1State439.MATCH:
        return B2ContextIngredient516(state, "D1_HIGHER_LOW_NOT_ESTABLISHED")
    if hl is None or any(x.selected is None or x.selected.close < hl for x in history[l2+1:]):
        return B2ContextIngredient516(S1State439.NONMATCH, "D1_CRITICAL_LOW_BROKEN")
    return B2ContextIngredient516(S1State439.MATCH, "D1_RISING_STRUCTURE_CANDIDATE", hh, hl)


def _support516(inputs: BaselineResolvedInputs, p: B2SupportWindow516,
                anchor: CanonicalCandleV12, trend: B2ContextIngredient516) -> B2ContextIngredient516:
    history, state = history516(rows516(inputs, p.timeframe), p.start, p.stop, anchor)
    if history is None:
        return B2ContextIngredient516(state, "EXPLICIT_SUPPORT_WINDOW_UNRESOLVED")
    pivot, state = pivot516(history, p.pivot_index, p.policy, StructureSide.LOW,
                           anchor.market_bar_key.bar_start_utc)
    if state is not S1State439.MATCH:
        return B2ContextIngredient516(state, "SUPPORT_PIVOT_NOT_ESTABLISHED")
    price, hl = pivot.pivot_price, trend.private_d1_hl
    if price is None or hl is None:
        return B2ContextIngredient516(S1State439.BLOCKED, "SUPPORT_OR_CRITICAL_LOW_MISSING")
    if price < hl or anchor.close < price or any(
            x.selected is None or x.selected.close < price for x in history[p.pivot_index+1:]):
        return B2ContextIngredient516(S1State439.NONMATCH, "SUPPORT_OR_CRITICAL_LOW_BROKEN")
    return B2ContextIngredient516(S1State439.MATCH, "D1_RISING_AND_EXPLICIT_SUPPORT_CANDIDATE_ONLY",
                                 trend.private_d1_hh, hl, price)


def _context516(inputs: BaselineResolvedInputs, p: B2ContextPlan516) -> B2ContextIngredient516:
    anchors = rows516(inputs, Timeframe.M15)
    if p.anchor_index >= len(anchors):
        return B2ContextIngredient516(S1State439.MISSING, "EXACT_M15_ANCHOR_MISSING")
    anchor = eligible516(anchors[p.anchor_index], inputs.as_of_utc)
    if anchor is None:
        return B2ContextIngredient516(S1State439.BLOCKED, "M15_ANCHOR_NOT_CAUSAL")
    d = p.trend
    history, state = history516(rows516(inputs, Timeframe.D1), d.start, d.stop, anchor)
    if history is None:
        return B2ContextIngredient516(state, "D1_TREND_WINDOW_UNRESOLVED")
    trend = trend516(history, d, anchor.market_bar_key.bar_start_utc)
    if trend.state is not S1State439.MATCH:
        return trend
    return _support516(inputs, p.support, anchor, trend)


def inspect_b2_context516_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B2ContextPlan516) -> B2Preview516:
    if type(inputs) is not BaselineResolvedInputs or type(strategy) is not Strategy or variant_id != "B2/BASE":
        raise ValueError("MST_516_EXACT_SCOPE")
    _validate516(plan)
    route = route516(inputs, strategy, "R0", plan.support.timeframe)
    return B2Preview516(((route, _context516(inputs, plan)),))

"""§541 B4 first confirmed HL and later causal micro-high breakout candidate."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import B2PivotPolicy516, Rows516, eligible516, history516, pivot516, rows516, sequence516, _policy516, _Router516
from .b4_early540 import B4EarlyPlan540, B4EarlyIngredient540, inspect_b4_early540_preview
from .causal_structure_geometry import StructureSide, _cross_tf_identity, _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4ConfirmPlan541:
    prior: B4EarlyPlan540
    timeframe: Timeframe
    history_start: int
    target_index: int
    high_index: int
    policy: B2PivotPolicy516
    d1_stop: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B4ConfirmIngredient541:
    state: RangeState385
    reason: str
    private_prior: B4EarlyIngredient540
    private_pivot: Decimal | None = None
    private_confirmation: Decimal | None = None
    private_confirmed_at: datetime | None = None


def _validate541(p: B4ConfirmPlan541) -> None:
    if type(p) is not B4ConfirmPlan541 or type(p.prior) is not B4EarlyPlan540:
        raise ValueError("MST_541_EXACT_PRIOR")
    if type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.M15, Timeframe.H1, Timeframe.D1):
        raise ValueError("MST_541_EXPLICIT_TARGET_FRAME")
    _policy516(p.policy)
    if any(type(v) is not int for v in (p.history_start, p.target_index, p.high_index, p.d1_stop)):
        raise ValueError("MST_541_EXACT_INDICES")
    if not 0 <= p.history_start < p.target_index < 512:
        raise ValueError("MST_541_BOUNDED_PATH")
    if not p.policy.left_count <= p.high_index < p.target_index-p.history_start-p.policy.right_count:
        raise ValueError("MST_541_PIVOT_WITNESS")
    if not p.prior.atr_stop <= p.d1_stop <= 512:
        raise ValueError("MST_541_D1_PREFIX")
    if p.timeframe is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_541_D1_TARGET_PREFIX")
    if any(type(v) is not str or not v.strip() for v in (p.event_id, p.event_revision)):
        raise ValueError("MST_541_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_541_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)


def _path541(rows: Rows516, p: B4ConfirmPlan541, early: CanonicalCandleV12,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    known = early.verified_at_utc
    cutoff = target.market_bar_key.bar_start_utc
    if known is None or cutoff <= known:
        return None
    if any(r.market_bar_key.bar_start_utc >= known for r in rows[:p.history_start]):
        return None
    bars = sequence516(rows[p.history_start:p.target_index], cutoff)
    if not bars or bars[0].market_bar_key.bar_start_utc < known:
        return None
    same = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _source_identity)
    cross = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _cross_tf_identity)
    if same(bars[0]) != same(target) or cross(early) != cross(target):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a, b in zip(bars, bars[1:]+[target])):
        return None
    return bars


def _floor541(bars: list[CanonicalCandleV12], base: B4EarlyIngredient540) -> RangeState385:
    hl, bottom = base.private_hl, base.private_prior.private_prior_bottom
    if hl is None or bottom is None:
        return RangeState385.BLOCKED
    if any(b.close < hl or b.low <= bottom for b in bars):
        return RangeState385.NONMATCH
    return RangeState385.MATCH


def _daily541(inputs: BaselineResolvedInputs, p: B4ConfirmPlan541,
              base: B4EarlyIngredient540, target: CanonicalCandleV12) -> RangeState385:
    rows, state = history516(rows516(inputs, Timeframe.D1), p.prior.atr_stop-1, p.d1_stop, target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(rows, target.market_bar_key.bar_start_utc)
    if bars is None:
        return RangeState385.BLOCKED
    return _floor541(bars[1:], base)


def _pivot541(rows: Rows516, p: B4ConfirmPlan541,
              target: CanonicalCandleV12) -> tuple[Decimal | None, RangeState385]:
    history = rows[p.history_start:p.target_index]
    cutoff = target.market_bar_key.bar_start_utc
    proof, state = pivot516(history, p.high_index, p.policy, StructureSide.HIGH, cutoff)
    if state is not S1State439.MATCH:
        return None, RangeState385.BLOCKED if state is S1State439.BLOCKED else RangeState385.NONMATCH
    if proof.pivot_price is None or proof.witness_known_at_utc is None:
        return None, RangeState385.BLOCKED
    for i in range(p.high_index+1, len(history)-p.policy.right_count):
        _, later = pivot516(history, i, p.policy, StructureSide.HIGH, cutoff)
        if later is not S1State439.NONMATCH:
            return None, RangeState385.BLOCKED
    return proof.pivot_price, RangeState385.MATCH


def _shape541(p: B4ConfirmPlan541, base: B4EarlyIngredient540,
              bars: list[CanonicalCandleV12], target: CanonicalCandleV12,
              level: Decimal) -> B4ConfirmIngredient541:
    if (target.source_event_ids.count(p.event_id) != 1 or p.event_id == base.private_event_id
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B4ConfirmIngredient541(RangeState385.BLOCKED, "RF_EVENT_ID_REVISION_CLOCK", base)
    state = _floor541(bars+[target], base)
    if state is not RangeState385.MATCH:
        return B4ConfirmIngredient541(state, "RF_HL_OR_BOTTOM_INVALIDATED", base)
    if any(b.close > level for b in bars[p.high_index+p.policy.right_count+1:]) or target.close <= level:
        return B4ConfirmIngredient541(RangeState385.NONMATCH, "RF_NOT_FIRST_CLOSED_MICRO_BREAK", base, level)
    return B4ConfirmIngredient541(RangeState385.MATCH, "RF_FIRST_HL_MICRO_BREAK_CANDIDATE_ONLY",
                                  base, level, target.close, target.verified_at_utc)


def _confirm541(inputs: BaselineResolvedInputs, p: B4ConfirmPlan541,
                base: B4EarlyIngredient540) -> B4ConfirmIngredient541:
    if base.state is not RangeState385.MATCH:
        return B4ConfirmIngredient541(RangeState385.BLOCKED, "RF_EARLY_NOT_MATCHED", base)
    rows = rows516(inputs, p.timeframe)
    if p.target_index >= len(rows):
        return B4ConfirmIngredient541(RangeState385.MISSING, "RF_TARGET_MISSING", base)
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    early = eligible516(rows516(inputs, Timeframe.M15)[p.prior.target_index], inputs.as_of_utc)
    if target is None or early is None or early.verified_at_utc != base.private_known:
        return B4ConfirmIngredient541(RangeState385.BLOCKED, "RF_TARGET_OR_EARLY_UNQUALIFIED", base)
    bars = _path541(rows, p, early, target)
    if bars is None:
        return B4ConfirmIngredient541(RangeState385.BLOCKED, "RF_PATH_NOT_CAUSAL", base)
    state = _daily541(inputs, p, base, target)
    if state is not RangeState385.MATCH:
        return B4ConfirmIngredient541(state, "RF_D1_FLOOR_UNRESOLVED", base)
    level, state = _pivot541(rows, p, target)
    if level is None:
        return B4ConfirmIngredient541(state, "RF_MICRO_HIGH_UNRESOLVED", base)
    return _shape541(p, base, bars, target, level)


def inspect_b4_confirm541_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B4ConfirmPlan541) -> RangeEnginePreview385:
    _validate541(plan)
    preview = inspect_b4_early540_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    base = preview.assessments[-1][1]
    if type(base) is not B4EarlyIngredient540:
        raise ValueError("MST_541_EXACT_RE_PROOF")
    route = cast(_Router516, route_phase_inputs)(inputs, zone_id="B4", strategy=strategy,
        variant_id=variant_id, phase="R_F")
    return RangeEnginePreview385(preview.assessments+((route, _confirm541(inputs, plan, base)),))

"""§552 B5 later verified H1/D1 former-pivot support-hold candidate."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import Rows516, eligible516, rows516, sequence516, _Router516
from .b5_early551 import B5EarlyPlan551, B5EarlyIngredient551, inspect_b5_early551_preview
from .causal_structure_geometry import _cross_tf_identity
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5SupportPlan552:
    prior: B5EarlyPlan551
    timeframe: Timeframe
    history_start: int
    target_index: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B5SupportIngredient552:
    state: RangeState385
    reason: str
    private_prior: B5EarlyIngredient551
    private_pivot: Decimal | None = None
    private_support_bar: CanonicalCandleV12 | None = None
    private_support_known: datetime | None = None


def _validate552(p: B5SupportPlan552) -> None:
    if type(p) is not B5SupportPlan552 or type(p.prior) is not B5EarlyPlan551:
        raise ValueError("MST_552_EXACT_PRIOR")
    if type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.H1, Timeframe.D1):
        raise ValueError("MST_552_EXPLICIT_SUPPORT_FRAME")
    if any(type(i) is not int for i in (p.history_start, p.target_index)):
        raise ValueError("MST_552_EXACT_INDICES")
    if not 0 <= p.history_start <= p.target_index < 512:
        raise ValueError("MST_552_BOUNDED_PATH")
    if any(type(v) is not str or not v.strip() for v in (p.event_id, p.event_revision)):
        raise ValueError("MST_552_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_552_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)


def _path552(rows: Rows516, p: B5SupportPlan552, early: CanonicalCandleV12,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    known, cutoff = early.verified_at_utc, target.verified_at_utc
    if known is None or cutoff is None:
        return None
    if any(s.market_bar_key.bar_start_utc >= known for s in rows[:p.history_start]):
        return None
    path = sequence516(rows[p.history_start:p.target_index+1], cutoff)
    if not path or path[0].market_bar_key.bar_start_utc < known:
        return None
    cross = cast(Callable[[CanonicalCandleV12], tuple[object, ...]], _cross_tf_identity)
    if cross(path[0]) != cross(early):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a, b in zip(path, path[1:])):
        return None
    return path


def _shape552(p: B5SupportPlan552, base: B5EarlyIngredient551,
              path: list[CanonicalCandleV12], target: CanonicalCandleV12) -> B5SupportIngredient552:
    pivot = base.private_pivot
    if pivot is None:
        return B5SupportIngredient552(RangeState385.BLOCKED, "RF_EXACT_PIVOT_MISSING", base)
    if (target.source_event_ids.count(p.event_id) != 1
            or p.event_id in (base.private_event_id, p.prior.prior.prior.origin.event_id)
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B5SupportIngredient552(RangeState385.BLOCKED, "RF_SUPPORT_EVENT_REVISION_CLOCK", base)
    if any(b.close < pivot for b in path):
        return B5SupportIngredient552(RangeState385.NONMATCH, "RF_FORMER_PIVOT_NOT_HELD", base, pivot)
    return B5SupportIngredient552(RangeState385.MATCH, "RF_SUPPORT_HOLD_CANDIDATE_ONLY",
                                  base, pivot, target, target.verified_at_utc)


def _support552(inputs: BaselineResolvedInputs, p: B5SupportPlan552,
                base: B5EarlyIngredient551) -> B5SupportIngredient552:
    if base.state is not RangeState385.MATCH:
        return B5SupportIngredient552(RangeState385.BLOCKED, "R_E_NOT_MATCHED", base)
    rows = rows516(inputs, p.timeframe)
    if p.target_index >= len(rows):
        return B5SupportIngredient552(RangeState385.MISSING, "RF_SUPPORT_MISSING", base)
    target = eligible516(rows[p.target_index], inputs.as_of_utc)
    early = eligible516(rows516(inputs, Timeframe.M15)[p.prior.target_index], inputs.as_of_utc)
    if target is None or early is None or early.verified_at_utc != base.private_known:
        return B5SupportIngredient552(RangeState385.BLOCKED, "RF_SUPPORT_OR_EARLY_UNQUALIFIED", base)
    path = _path552(rows, p, early, target)
    if path is None:
        return B5SupportIngredient552(RangeState385.BLOCKED, "RF_SUPPORT_PATH_NOT_CAUSAL", base)
    return _shape552(p, base, path, target)


def inspect_b5_support552_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                   variant_id: str, plan: B5SupportPlan552) -> RangeEnginePreview385:
    _validate552(plan)
    preview = inspect_b5_early551_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    base = preview.assessments[-1][1]
    if type(base) is not B5EarlyIngredient551:
        raise ValueError("MST_552_EXACT_RE_PROOF")
    route = cast(_Router516, route_phase_inputs)(inputs, zone_id="B5", strategy=strategy,
                                               variant_id=variant_id, phase="R_F", selected_frame=plan.timeframe)
    return RangeEnginePreview385(preview.assessments+((route, _support552(inputs, plan, base)),))

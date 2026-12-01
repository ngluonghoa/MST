"""§551 B5 closed M15 reclaim and separate failed-break candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import eligible516, rows516, _Router516
from .b5_retest550 import B5RetestPlan550, B5RetestIngredient550, inspect_b5_retest550_preview
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5EarlyPlan551:
    prior: B5RetestPlan550
    target_index: int
    atr_start: int
    atr_stop: int
    candidate_epsilon: Decimal | None
    event_id: str
    event_revision: str
    event_known_at_utc: datetime
    expires_at_utc: datetime


@dataclass(frozen=True)
class B5EarlyIngredient551:
    state: RangeState385
    reason: str
    private_prior: B5RetestIngredient550
    private_pivot: Decimal | None = None
    private_reclaim: Decimal | None = None
    private_event_id: str | None = None
    private_known: datetime | None = None


class _ATR551(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B5EarlyPlan551,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate551(p: B5EarlyPlan551, variant: str) -> None:
    if type(p) is not B5EarlyPlan551 or type(p.prior) is not B5RetestPlan550:
        raise ValueError("MST_551_EXACT_PRIOR")
    if any(type(i) is not int for i in (p.target_index,p.atr_start,p.atr_stop)):
        raise ValueError("MST_551_EXACT_INDICES")
    expected = p.prior.target_index + (1 if variant == "B5/E_FAILED_BREAK" else 0)
    if p.target_index != expected or not 0 <= expected < 512:
        raise ValueError("MST_551_EXACT_VARIANT_TARGET")
    if not 0 <= p.atr_start < p.atr_stop <= 512 or p.atr_stop-p.atr_start < 15:
        raise ValueError("MST_551_ATR_WINDOW")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_551_EXPLICIT_EPSILON")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_551_EVENT_IDENTITY")
    if any(type(t) is not datetime or t.utcoffset() != timedelta(0)
           for t in (p.event_known_at_utc,p.expires_at_utc)):
        raise ValueError("MST_551_UTC_CLOCK")


def _shape551(inputs: BaselineResolvedInputs,p: B5EarlyPlan551,base: B5RetestIngredient550,
              target: CanonicalCandleV12,variant: str) -> B5EarlyIngredient551:
    pivot, prior = base.private_pivot, base.private_target
    if pivot is None or prior is None:
        return B5EarlyIngredient551(RangeState385.BLOCKED,"EARLY_PIVOT_OR_RETEST_MISSING",base)
    if (target.source_event_ids.count(p.event_id) != 1 or p.event_id == p.prior.prior.origin.event_id
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc or p.event_known_at_utc > p.expires_at_utc):
        return B5EarlyIngredient551(RangeState385.BLOCKED,"EARLY_EVENT_REVISION_CLOCK_EXPIRY",base)
    if variant == "B5/E_FAILED_BREAK":
        identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
        if prior.verified_at_utc is None or prior.verified_at_utc > target.market_bar_key.bar_start_utc or identity(prior) != identity(target):
            return B5EarlyIngredient551(RangeState385.BLOCKED,"FAILED_BREAK_PATH_NOT_CAUSAL",base)
        geometry = prior.close < pivot and target.close > pivot
    else:
        geometry = target.low <= pivot < target.close
    if not geometry:
        return B5EarlyIngredient551(RangeState385.NONMATCH,"EARLY_VARIANT_GEOMETRY",base,pivot,target.close)
    atr = cast(_ATR551,inspect_target_d1_atr)(inputs,p,target)
    if atr is None or atr <= 0:
        return B5EarlyIngredient551(RangeState385.BLOCKED,"EARLY_ATR_MISSING",base)
    k = p.candidate_epsilon
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if target.close > pivot+k*atr else RangeState385.NONMATCH
    return B5EarlyIngredient551(state,"CLOSED_RECLAIM_CANDIDATE_ONLY",base,pivot,target.close,p.event_id,target.verified_at_utc)


def _early551(inputs: BaselineResolvedInputs,p: B5EarlyPlan551,base: B5RetestIngredient550,
              variant: str) -> B5EarlyIngredient551:
    if base.state is not RangeState385.MATCH:
        return B5EarlyIngredient551(RangeState385.BLOCKED,"R_C_NOT_MATCHED",base)
    rows = rows516(inputs,Timeframe.M15)
    if p.target_index >= len(rows) or p.atr_stop > len(rows516(inputs,Timeframe.D1)):
        return B5EarlyIngredient551(RangeState385.MISSING,"EARLY_TARGET_OR_ATR_MISSING",base)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None:
        return B5EarlyIngredient551(RangeState385.BLOCKED,"EARLY_TARGET_NOT_CAUSAL",base)
    return _shape551(inputs,p,base,target,variant)


def inspect_b5_early551_preview(inputs: BaselineResolvedInputs,*,strategy: Strategy,
                                 variant_id: str,plan: B5EarlyPlan551) -> RangeEnginePreview385:
    _validate551(plan,variant_id)
    preview = inspect_b5_retest550_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    base = preview.assessments[-1][1]
    if type(base) is not B5RetestIngredient550:
        raise ValueError("MST_551_EXACT_RC_PROOF")
    route = cast(_Router516,route_phase_inputs)(inputs,zone_id="B5",strategy=strategy,variant_id=variant_id,phase="R_E")
    return RangeEnginePreview385(preview.assessments+((route,_early551(inputs,plan,base,variant_id)),))

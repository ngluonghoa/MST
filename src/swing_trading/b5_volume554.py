"""§554 B5 independently witnessed raw H1/D1 relative-volume candidate."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Protocol, cast

from .b1_rf_volume505 import B1RFVolumePlan505, _compute505, _validate505
from .b2_context516 import Rows516, eligible516, rows516
from .b5_confirm553 import B5ConfirmPlan553, B5ConfirmIngredient553, inspect_b5_confirm553_preview
from .causal_indicators import CausalIndicatorResult, IndicatorState
from .causal_structure_geometry import _cross_tf_identity
from .contracts import Strategy
from .market_data import PriceBasis, Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5VolumePlan554:
    prior: B5ConfirmPlan553
    timeframe: Timeframe
    target_index: int
    event_id: str
    event_revision: str
    event_known_at_utc: datetime
    volume: B1RFVolumePlan505


@dataclass(frozen=True)
class B5VolumeIngredient554:
    state: RangeState385
    reason: str
    private_prior: B5ConfirmIngredient553
    private_rvol: CausalIndicatorResult | None = None
    private_volume_bar: CanonicalCandleV12 | None = None


class _Compute554(Protocol):
    def __call__(self, rows: Rows516, p: B1RFVolumePlan505,
                 target: CanonicalCandleV12) -> CausalIndicatorResult: ...


def _validate554(p: B5VolumePlan554) -> None:
    if type(p) is not B5VolumePlan554 or type(p.prior) is not B5ConfirmPlan553:
        raise ValueError("MST_554_EXACT_RF_PRIOR")
    if type(p.timeframe) is not Timeframe or p.timeframe not in (Timeframe.H1,Timeframe.D1):
        raise ValueError("MST_554_EXPLICIT_VOLUME_FRAME")
    if type(p.target_index) is not int or not 0 <= p.target_index < 512:
        raise ValueError("MST_554_EXACT_TARGET_INDEX")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_554_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_554_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)
    cast(Callable[[B1RFVolumePlan505],None],_validate505)(p.volume)


def _bound554(p: B5VolumePlan554, base: B5ConfirmIngredient553,
              target: CanonicalCandleV12) -> bool:
    prior = base.private_candidate
    if prior is None or prior.verified_at_utc is None or target.verified_at_utc is None:
        return False
    cross = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if cross(target) != cross(prior) or target.market_bar_key.price_basis is not PriceBasis.RAW:
        return False
    if target != prior and target.market_bar_key.bar_start_utc < prior.verified_at_utc:
        return False
    return (target.source_event_ids.count(p.event_id) == 1
            and p.event_revision == target.observation_revision.source_revision_or_payload_digest
            and p.event_known_at_utc == target.verified_at_utc)


def _volume554(inputs: BaselineResolvedInputs, p: B5VolumePlan554,
               base: B5ConfirmIngredient553) -> B5VolumeIngredient554:
    if base.state is not RangeState385.MATCH:
        return B5VolumeIngredient554(RangeState385.BLOCKED,"RF_GEOMETRY_NOT_MATCHED",base)
    rows = rows516(inputs,p.timeframe)
    i = p.target_index
    if i < 20 or i >= len(rows):
        return B5VolumeIngredient554(RangeState385.MISSING,"RF_EXACT_PRIOR20_MISSING",base)
    target = eligible516(rows[i],inputs.as_of_utc)
    if target is None or not _bound554(p,base,target):
        return B5VolumeIngredient554(RangeState385.BLOCKED,"RF_RAW_VOLUME_SCOPE_NOT_CAUSAL",base)
    pivot = base.private_prior.private_pivot
    if pivot is None or target.close < pivot:
        return B5VolumeIngredient554(RangeState385.NONMATCH,"RF_SUPPORT_NOT_HELD_AT_VOLUME",base)
    result = cast(_Compute554,_compute505)(rows[i-20:i+1],p.volume,target)
    if result.state is not IndicatorState.COMPUTED_UNCALIBRATED or result.value is None:
        return B5VolumeIngredient554(RangeState385.BLOCKED,"RF_RAW_VOLUME_WITNESS_BLOCKED",base,result)
    k = p.volume.candidate_min_rvol
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if result.value >= k else RangeState385.NONMATCH
    return B5VolumeIngredient554(state,"RF_RAW_MATCHED_RVOL_CANDIDATE_ONLY",base,result,target)


def inspect_b5_volume554_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B5VolumePlan554) -> RangeEnginePreview385:
    _validate554(plan)
    preview = inspect_b5_confirm553_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,base = preview.assessments[-1]
    if type(base) is not B5ConfirmIngredient553:
        raise ValueError("MST_554_EXACT_RF_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_volume554(inputs,plan,base)),))

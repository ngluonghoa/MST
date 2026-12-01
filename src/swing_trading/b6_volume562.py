"""§562 B6 same-cross raw matched RVOL candidate, no default or approval."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Protocol, cast

from .b2_context516 import eligible516, rows516
from .b6_baseline_preview387 import (
    B6CompressionPlan396, B6EnginePlan387, B6EnginePreview387, B6H1RFPlan393,
    B6Ingredient387, B6RFPlan388, B6State387, inspect_b6_baseline_preview,
    inspect_b6_compression_preview,
)
from .causal_compression_breakout404 import CompressionD1RFPlan404, CompressionH1RFPlan405
from .causal_indicators import CausalIndicatorResult, IndicatorState
from .contracts import Strategy
from .market_data import PriceBasis, Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B6VolumePlan562:
    prior: B6EnginePlan387 | B6CompressionPlan396
    policy_version: str
    known_at_utc: datetime
    candidate_min_rvol: Decimal | None
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B6VolumeIngredient562:
    state: RangeState385
    reason: str
    private_prior: B6Ingredient387
    private_rvol: CausalIndicatorResult | None = None
    private_volume_bar: CanonicalCandleV12 | None = None


class _Inspect562(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, strategy: Strategy,
                 variant_id: str, plan: B6EnginePlan387 | B6CompressionPlan396) -> B6EnginePreview387: ...


def _validate562(p: B6VolumePlan562) -> None:
    if type(p) is not B6VolumePlan562 or type(p.prior) not in (B6EnginePlan387,B6CompressionPlan396):
        raise ValueError("MST_562_EXACT_PRIOR")
    if any(type(v) is not str or not v.strip() for v in (p.policy_version,p.event_id,p.event_revision)):
        raise ValueError("MST_562_EXPLICIT_POLICY_EVENT")
    if any(type(v) is not datetime or v.utcoffset() != timedelta(0)
           for v in (p.known_at_utc,p.event_known_at_utc)):
        raise ValueError("MST_562_EXACT_UTC_CLOCK")
    k = p.candidate_min_rvol
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k <= 0):
        raise ValueError("MST_562_EXPLICIT_RVOL")


def _frame562(p: B6VolumePlan562) -> Timeframe:
    rf = p.prior.rf
    if type(rf) in (B6H1RFPlan393,CompressionH1RFPlan405):
        return Timeframe.H1
    if type(rf) in (B6RFPlan388,CompressionD1RFPlan404):
        return Timeframe.D1
    raise ValueError("MST_562_EXACT_RF_PLAN")


def _bound562(p: B6VolumePlan562, target: CanonicalCandleV12) -> bool:
    return (target.market_bar_key.price_basis is PriceBasis.RAW
            and target.source_event_ids.count(p.event_id) == 1
            and target.observation_revision.source_revision_or_payload_digest == p.event_revision
            and target.verified_at_utc == p.event_known_at_utc
            and p.known_at_utc <= target.market_bar_key.bar_start_utc)


def _volume562(inputs: BaselineResolvedInputs, p: B6VolumePlan562,
               prior: B6Ingredient387) -> B6VolumeIngredient562:
    if prior.state is not B6State387.MATCH:
        return B6VolumeIngredient562(RangeState385.BLOCKED,"RF_CROSS_NOT_MATCHED",prior)
    rf = p.prior.rf
    if rf is None:
        raise ValueError("MST_562_EXACT_RF_PLAN")
    rows = rows516(inputs,_frame562(p))
    index = rf.breakout_index
    if index < 20 or index >= len(rows):
        return B6VolumeIngredient562(RangeState385.MISSING,"RF_EXACT_PRIOR20_MISSING",prior)
    target = eligible516(rows[index],inputs.as_of_utc)
    if target is None or not _bound562(p,target):
        return B6VolumeIngredient562(RangeState385.BLOCKED,"RF_EVENT_POLICY_OR_RAW_SCOPE_NOT_CAUSAL",prior)
    result = prior.rvol
    if result is None or result.state is not IndicatorState.COMPUTED_UNCALIBRATED or result.value is None:
        return B6VolumeIngredient562(RangeState385.BLOCKED,"RF_RAW_VOLUME_WITNESS_BLOCKED",prior,result)
    k = p.candidate_min_rvol
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if result.value >= k else RangeState385.NONMATCH
    return B6VolumeIngredient562(state,"RF_BOUND_RVOL_CANDIDATE_ONLY",prior,result,target)


def inspect_b6_volume562_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B6VolumePlan562) -> RangeEnginePreview385:
    _validate562(plan)
    _frame562(plan)
    inspect = (inspect_b6_baseline_preview if type(plan.prior) is B6EnginePlan387
               else inspect_b6_compression_preview)
    preview = cast(_Inspect562,inspect)(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if route.phase != "R_F" or type(prior) is not B6Ingredient387:
        raise ValueError("MST_562_EXACT_RF_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_volume562(inputs,plan,prior)),))

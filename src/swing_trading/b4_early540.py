"""§540 B4 closed M15 first-HL reclaim candidate, no action authority."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import eligible516, rows516, sequence516, _Router516
from .b4_pullback539 import B4PullbackPlan539, B4PullbackIngredient539, inspect_b4_pullback539_preview
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .replay import require_utc
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4EarlyPlan540:
    prior: B4PullbackPlan539
    target_index: int
    atr_start: int
    atr_stop: int
    candidate_epsilon: Decimal | None
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B4EarlyIngredient540:
    state: RangeState385
    reason: str
    private_prior: B4PullbackIngredient539
    private_hl: Decimal | None = None
    private_reclaim: Decimal | None = None
    private_event_id: str | None = None
    private_known: datetime | None = None


class _ATR540(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4EarlyPlan540,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate540(p: B4EarlyPlan540) -> None:
    if type(p) is not B4EarlyPlan540 or type(p.prior) is not B4PullbackPlan539:
        raise ValueError("MST_540_EXACT_PRIOR")
    if any(type(i) is not int for i in (p.target_index,p.atr_start,p.atr_stop)):
        raise ValueError("MST_540_EXACT_INDICES")
    w = p.prior.history_start+p.prior.low_index+p.prior.right_count
    if not w < p.target_index < 512 or not 0 <= p.atr_start < p.atr_stop <= 512:
        raise ValueError("MST_540_LATER_TARGET_AND_ATR")
    if p.atr_stop-p.atr_start < 15:
        raise ValueError("MST_540_ATR_WARMUP")
    k = p.candidate_epsilon
    if k is not None and (type(k) is not Decimal or not k.is_finite() or k < 0):
        raise ValueError("MST_540_EXPLICIT_EPSILON")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_540_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime:
        raise ValueError("MST_540_EVENT_CLOCK")
    require_utc(p.event_known_at_utc)


def _path540(inputs: BaselineResolvedInputs,p: B4EarlyPlan540,base: B4PullbackIngredient539,
             target: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    rows = rows516(inputs,Timeframe.M15)
    low = p.prior.history_start+p.prior.low_index
    cutoff = target.market_bar_key.bar_start_utc
    known = base.private_witness_known
    bars = sequence516(rows[low:p.target_index],cutoff)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if not bars or known is None or known > cutoff or identity(bars[0]) != identity(target):
        return None
    if any(a.verified_at_utc is None or a.verified_at_utc > b.market_bar_key.bar_start_utc
           for a,b in zip(bars,bars[1:])):
        return None
    return bars


def _shape540(inputs: BaselineResolvedInputs,p: B4EarlyPlan540,base: B4PullbackIngredient539,
              bars: list[CanonicalCandleV12],target: CanonicalCandleV12) -> B4EarlyIngredient540:
    bottom,hl = base.private_prior_bottom,base.private_pullback_low
    atr = cast(_ATR540,inspect_target_d1_atr)(inputs,p,target)
    if bottom is None or hl is None or atr is None or atr <= 0:
        return B4EarlyIngredient540(RangeState385.BLOCKED,"EARLY_HL_OR_ATR_MISSING",base)
    if (target.source_event_ids.count(p.event_id) != 1 or p.event_id == base.private_event_id
            or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B4EarlyIngredient540(RangeState385.BLOCKED,"EARLY_EVENT_ID_REVISION_CLOCK",base)
    level = bars[0].high
    after = bars[p.prior.right_count+1:]
    if any(b.low < hl for b in bars+[target]) or target.close <= level or any(b.close > level for b in after):
        return B4EarlyIngredient540(RangeState385.NONMATCH,"HL_INVALIDATED_OR_NOT_FIRST_RECLAIM",base,hl,level)
    k = p.candidate_epsilon
    state = RangeState385.DISTANCE if k is None else RangeState385.MATCH if hl > bottom+k*atr else RangeState385.NONMATCH
    return B4EarlyIngredient540(state,"FIRST_HL_CLOSED_RECLAIM_CANDIDATE_ONLY",base,hl,level,p.event_id,target.verified_at_utc)


def _early540(inputs: BaselineResolvedInputs,p: B4EarlyPlan540,base: B4PullbackIngredient539) -> B4EarlyIngredient540:
    if base.state is not RangeState385.MATCH:
        return B4EarlyIngredient540(RangeState385.BLOCKED,"R_C_NOT_MATCHED",base)
    rows = rows516(inputs,Timeframe.M15)
    if p.target_index >= len(rows) or p.atr_stop > len(rows516(inputs,Timeframe.D1)):
        return B4EarlyIngredient540(RangeState385.MISSING,"EARLY_TARGET_OR_ATR_MISSING",base)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None:
        return B4EarlyIngredient540(RangeState385.BLOCKED,"EARLY_TARGET_NOT_CAUSAL",base)
    bars = _path540(inputs,p,base,target)
    if bars is None:
        return B4EarlyIngredient540(RangeState385.BLOCKED,"EARLY_PATH_NOT_CAUSAL",base)
    return _shape540(inputs,p,base,bars,target)


def inspect_b4_early540_preview(inputs: BaselineResolvedInputs,*,strategy: Strategy,
                                variant_id: str,plan: B4EarlyPlan540) -> RangeEnginePreview385:
    _validate540(plan)
    preview = inspect_b4_pullback539_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    base = preview.assessments[-1][1]
    if type(base) is not B4PullbackIngredient539:
        raise ValueError("MST_540_EXACT_RC_PROOF")
    route = cast(_Router516,route_phase_inputs)(inputs,zone_id="B4",strategy=strategy,variant_id=variant_id,phase="R_E")
    return RangeEnginePreview385(preview.assessments+((route,_early540(inputs,plan,base)),))

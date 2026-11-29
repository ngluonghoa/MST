"""§518 B2 M15 higher-low reclaim candidate; exact closed causal event."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Callable, cast

from .b2_context516 import (
    B2PivotPolicy516, B2Preview516, eligible516, rows516, sequence516,
    rising_pair516, route516, _policy516,
)
from .b2_pullback517 import B2PullbackPlan517, B2PullbackIngredient517, inspect_b2_pullback517_preview
from .causal_structure_geometry import StructureSide, _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2EarlyPlan518:
    prior: B2PullbackPlan517
    target_index: int
    higher_low_index: int
    policy: B2PivotPolicy516
    event_id: str
    event_revision: str
    event_known_at_utc: datetime


@dataclass(frozen=True)
class B2EarlyIngredient518:
    state: S1State439
    reason: str
    private_prior: B2PullbackIngredient517
    private_hl: Decimal | None = None
    private_reclaim_level: Decimal | None = None
    private_event_id: str | None = None
    private_early_known: datetime | None = None


def _validate518(p: B2EarlyPlan518) -> None:
    if type(p) is not B2EarlyPlan518 or type(p.prior) is not B2PullbackPlan517:
        raise ValueError("MST_518_EXACT_EARLY_PLAN")
    _policy516(p.policy)
    if any(type(i) is not int for i in (p.target_index,p.higher_low_index)):
        raise ValueError("MST_518_EXACT_INDICES")
    if not p.prior.target_index+p.policy.right_count < p.higher_low_index < p.target_index-p.policy.right_count or p.target_index >= 512:
        raise ValueError("MST_518_EXACT_HL_RIGHT_WITNESS")
    if any(type(v) is not str or not v.strip() for v in (p.event_id,p.event_revision)):
        raise ValueError("MST_518_EXACT_EVENT_IDENTITY")
    if type(p.event_known_at_utc) is not datetime or p.event_known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_518_EVENT_CLOCK")


def _shape518(p: B2EarlyPlan518, prior: B2PullbackIngredient517,
              bars: list[CanonicalCandleV12], target: CanonicalCandleV12,
              hl: Decimal) -> B2EarlyIngredient518:
    support, floor = prior.private_context.private_support, prior.private_context.private_d1_hl
    if support is None or floor is None:
        return B2EarlyIngredient518(S1State439.BLOCKED,"B2_SUPPORT_OR_FLOOR_MISSING",prior)
    level = bars[p.higher_low_index-p.prior.prior.anchor_index].high
    if (p.event_id not in target.source_event_ids or p.event_revision != target.observation_revision.source_revision_or_payload_digest
            or p.event_known_at_utc != target.verified_at_utc):
        return B2EarlyIngredient518(S1State439.BLOCKED,"M15_EVENT_ID_REVISION_OR_CLOCK",prior)
    if (any(x.close < support or x.low < floor for x in bars+[target])
            or bars[-1].close > level or target.close <= level):
        return B2EarlyIngredient518(S1State439.NONMATCH,"M15_HL_RECLAIM_OR_SUPPORT_FAILED",prior,hl,level)
    return B2EarlyIngredient518(S1State439.MATCH,"M15_HL_RECLAIM_CANDIDATE_ONLY",prior,hl,level,p.event_id,target.verified_at_utc)


def _early518(inputs: BaselineResolvedInputs, p: B2EarlyPlan518,
              prior: B2PullbackIngredient517) -> B2EarlyIngredient518:
    if prior.state is not S1State439.MATCH:
        return B2EarlyIngredient518(S1State439.BLOCKED,"B2_R_C_NOT_MATCHED",prior)
    rows = rows516(inputs,Timeframe.M15)
    if p.target_index >= len(rows):
        return B2EarlyIngredient518(S1State439.MISSING,"M15_RECLAIM_TARGET_MISSING",prior)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None:
        return B2EarlyIngredient518(S1State439.BLOCKED,"M15_RECLAIM_TARGET_NOT_CAUSAL",prior)
    start = p.prior.prior.anchor_index
    history = rows[start:p.target_index]
    cutoff = target.market_bar_key.bar_start_utc
    bars = sequence516(history,cutoff)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if not bars or identity(bars[0]) != identity(target):
        return B2EarlyIngredient518(S1State439.BLOCKED,"M15_RECLAIM_PATH_NOT_CAUSAL",prior)
    hl,state = rising_pair516(history,(p.prior.target_index-start,p.higher_low_index-start),
                              p.policy,StructureSide.LOW,cutoff)
    if state is not S1State439.MATCH or hl is None:
        return B2EarlyIngredient518(state if hl is None and state is not S1State439.MATCH else S1State439.BLOCKED,
                                    "M15_HIGHER_LOW_NOT_ESTABLISHED",prior)
    return _shape518(p,prior,bars,target,hl)


def inspect_b2_early518_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B2EarlyPlan518) -> B2Preview516:
    _validate518(plan)
    previous = inspect_b2_pullback517_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    prior = previous.assessments[-1][1]
    if type(prior) is not B2PullbackIngredient517:
        raise ValueError("MST_518_EXACT_PULLBACK_PROOF")
    return B2Preview516(previous.assessments+((route516(inputs,strategy,"R_E"),_early518(inputs,plan,prior)),))

"""§513 B1 causal raw D1 liquidity candidate after settlement, not capacity."""
from dataclasses import dataclass

from .b1_decline499 import B1Preview499
from .b1_settlement512 import B1SettlementPlan512,inspect_b1_settlement512_preview
from .b8_liquidity428 import B8LiquidityPlan428,inspect_liquidity428,validate_liquidity428
from .market_data import Timeframe
from .s1_context_preview439 import S1State439


@dataclass(frozen=True)
class B1LiquidityPlan513:
    prior: B1SettlementPlan512
    liquidity: B8LiquidityPlan428


@dataclass(frozen=True)
class B1LiquidityIngredient513:
    state: S1State439
    reason: str
    private_prior: object
    private_liquidity: object


def _state513(r):
    if r.state=="BLOCKED":
        return S1State439.BLOCKED
    if r.state=="MISSING_INPUT":
        return S1State439.MISSING
    if r.candidate_match is None:
        return S1State439.DISTANCE
    return S1State439.MATCH if r.candidate_match else S1State439.NONMATCH


def _liquid513(inputs,rf,p,strategy):
    r=inspect_liquidity428(inputs.snapshots_for(Timeframe.D1),
        rf.private_prior.private_candidate,p.liquidity,strategy=strategy)
    return B1LiquidityIngredient513(_state513(r),r.reason,rf,r)


def inspect_b1_liquidity513_preview(inputs,*,strategy,variant_id,plan):
    if type(plan) is not B1LiquidityPlan513 or type(plan.prior) is not B1SettlementPlan512:
        raise ValueError("MST_513_EXACT_PRIOR")
    validate_liquidity428(plan.liquidity)
    preview=inspect_b1_settlement512_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    a=preview.assessments
    if len(a)!=4 or any(p.state is not S1State439.MATCH for _,p in a):
        return preview
    route,rf=a[-1]
    return B1Preview499(a[:-1]+((route,_liquid513(inputs,rf,plan,strategy)),))

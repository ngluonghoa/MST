"""§524 B2 causal raw D1 liquidity candidate; not order capacity."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b2_context516 import B2Preview516, Rows516, rows516
from .b2_settlement523 import B2SettlementPlan523, B2SettlementIngredient523, inspect_b2_settlement523_preview
from .b8_liquidity428 import B8LiquidityPlan428, B8LiquidityResult428, inspect_liquidity428, validate_liquidity428
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2LiquidityPlan524:
    prior: B2SettlementPlan523
    liquidity: B8LiquidityPlan428


@dataclass(frozen=True)
class B2LiquidityIngredient524:
    state: S1State439
    reason: str
    private_prior: B2SettlementIngredient523
    private_liquidity: B8LiquidityResult428 | None = None


class _Liquidity524(Protocol):
    def __call__(self, daily: Rows516, target: CanonicalCandleV12,
                 p: B8LiquidityPlan428, *, strategy: Strategy) -> B8LiquidityResult428: ...


def _state524(r: B8LiquidityResult428) -> S1State439:
    if r.state == "BLOCKED":
        return S1State439.BLOCKED
    if r.state == "MISSING_INPUT":
        return S1State439.MISSING
    if r.candidate_match is None:
        return S1State439.DISTANCE
    return S1State439.MATCH if r.candidate_match else S1State439.NONMATCH


def _liquid524(inputs: BaselineResolvedInputs, p: B2LiquidityPlan524,
               prior: B2SettlementIngredient523, strategy: Strategy) -> B2LiquidityIngredient524:
    target = prior.private_prior.private_candidate
    if prior.state is not S1State439.MATCH or target is None:
        return B2LiquidityIngredient524(S1State439.BLOCKED,"SETTLEMENT_NOT_MATCHED",prior)
    result = cast(_Liquidity524,inspect_liquidity428)(rows516(inputs,Timeframe.D1),target,
                                                     p.liquidity,strategy=strategy)
    return B2LiquidityIngredient524(_state524(result),result.reason,prior,result)


def inspect_b2_liquidity524_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B2LiquidityPlan524) -> B2Preview516:
    if type(plan) is not B2LiquidityPlan524 or type(plan.prior) is not B2SettlementPlan523:
        raise ValueError("MST_524_EXACT_PRIOR")
    cast(Callable[[B8LiquidityPlan428],None],validate_liquidity428)(plan.liquidity)
    preview = inspect_b2_settlement523_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B2SettlementIngredient523:
        raise ValueError("MST_524_EXACT_SETTLEMENT_PROOF")
    return B2Preview516(preview.assessments[:-1]+((route,_liquid524(inputs,plan,prior,strategy)),))

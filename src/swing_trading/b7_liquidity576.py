"""§576 B7 causal raw D1 liquidity candidate; not order capacity."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, rows516
from .b7_settlement575 import B7SettlementPlan575, B7SettlementIngredient575, inspect_b7_settlement575_preview
from .b8_liquidity428 import B8LiquidityPlan428, B8LiquidityResult428, inspect_liquidity428, validate_liquidity428
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B7LiquidityPlan576:
    prior: B7SettlementPlan575
    liquidity: B8LiquidityPlan428


@dataclass(frozen=True)
class B7LiquidityIngredient576:
    state: RangeState385
    reason: str
    private_prior: B7SettlementIngredient575
    private_liquidity: B8LiquidityResult428 | None = None


class _Liquidity576(Protocol):
    def __call__(self, daily: Rows516, target: CanonicalCandleV12,
                 p: B8LiquidityPlan428, *, strategy: Strategy) -> B8LiquidityResult428: ...


def _state576(r: B8LiquidityResult428) -> RangeState385:
    if r.state == "BLOCKED":
        return RangeState385.BLOCKED
    if r.state == "MISSING_INPUT":
        return RangeState385.MISSING
    if r.candidate_match is None:
        return RangeState385.DISTANCE
    return RangeState385.MATCH if r.candidate_match else RangeState385.NONMATCH


def _liquid576(inputs: BaselineResolvedInputs, p: B7LiquidityPlan576,
               prior: B7SettlementIngredient575, strategy: Strategy) -> B7LiquidityIngredient576:
    target = prior.private_prior.private_candidate
    if prior.state is not RangeState385.MATCH or target is None:
        return B7LiquidityIngredient576(RangeState385.BLOCKED,"SETTLEMENT_NOT_MATCHED",prior)
    result = cast(_Liquidity576,inspect_liquidity428)(rows516(inputs,Timeframe.D1),target,
                                                     p.liquidity,strategy=strategy)
    return B7LiquidityIngredient576(_state576(result),result.reason,prior,result)


def inspect_b7_liquidity576_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B7LiquidityPlan576) -> RangeEnginePreview385:
    if type(plan) is not B7LiquidityPlan576 or type(plan.prior) is not B7SettlementPlan575:
        raise ValueError("MST_576_EXACT_PRIOR")
    cast(Callable[[B8LiquidityPlan428],None],validate_liquidity428)(plan.liquidity)
    preview = inspect_b7_settlement575_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B7SettlementIngredient575:
        raise ValueError("MST_576_EXACT_SETTLEMENT_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_liquid576(inputs,plan,prior,strategy)),))

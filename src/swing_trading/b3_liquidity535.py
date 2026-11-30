"""§535 B3 causal raw D1 liquidity candidate; not order capacity."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, rows516
from .b3_settlement534 import B3SettlementPlan534, B3SettlementIngredient534, inspect_b3_settlement534_preview
from .b8_liquidity428 import B8LiquidityPlan428, B8LiquidityResult428, inspect_liquidity428, validate_liquidity428
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B3LiquidityPlan535:
    prior: B3SettlementPlan534
    liquidity: B8LiquidityPlan428


@dataclass(frozen=True)
class B3LiquidityIngredient535:
    state: RangeState385
    reason: str
    private_prior: B3SettlementIngredient534
    private_liquidity: B8LiquidityResult428 | None = None


class _Liquidity535(Protocol):
    def __call__(self, daily: Rows516, target: CanonicalCandleV12,
                 p: B8LiquidityPlan428, *, strategy: Strategy) -> B8LiquidityResult428: ...


def _state535(r: B8LiquidityResult428) -> RangeState385:
    if r.state == "BLOCKED":
        return RangeState385.BLOCKED
    if r.state == "MISSING_INPUT":
        return RangeState385.MISSING
    if r.candidate_match is None:
        return RangeState385.DISTANCE
    return RangeState385.MATCH if r.candidate_match else RangeState385.NONMATCH


def _liquid535(inputs: BaselineResolvedInputs, p: B3LiquidityPlan535,
               prior: B3SettlementIngredient534, strategy: Strategy) -> B3LiquidityIngredient535:
    target = prior.private_prior.private_candidate
    if prior.state is not RangeState385.MATCH or target is None:
        return B3LiquidityIngredient535(RangeState385.BLOCKED,"SETTLEMENT_NOT_MATCHED",prior)
    result = cast(_Liquidity535,inspect_liquidity428)(rows516(inputs,Timeframe.D1),target,
                                                     p.liquidity,strategy=strategy)
    return B3LiquidityIngredient535(_state535(result),result.reason,prior,result)


def inspect_b3_liquidity535_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B3LiquidityPlan535) -> RangeEnginePreview385:
    if type(plan) is not B3LiquidityPlan535 or type(plan.prior) is not B3SettlementPlan534:
        raise ValueError("MST_535_EXACT_PRIOR")
    cast(Callable[[B8LiquidityPlan428],None],validate_liquidity428)(plan.liquidity)
    preview = inspect_b3_settlement534_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B3SettlementIngredient534:
        raise ValueError("MST_535_EXACT_SETTLEMENT_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_liquid535(inputs,plan,prior,strategy)),))

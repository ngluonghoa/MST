"""§577 B7 same-size hypothetical portfolio budget; no account authority."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b7_liquidity576 import B7LiquidityPlan576, B7LiquidityIngredient576, inspect_b7_liquidity576_preview
from .b7_settlement575 import B7SettlementIngredient575
from .b7_session574 import B7SessionIngredient574
from .b7_risk572 import B7RiskIngredient572
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B7PortfolioPlan577:
    prior: B7LiquidityPlan576
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B7PortfolioIngredient577:
    state: RangeState385
    reason: str
    private_prior: B7LiquidityIngredient576
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget577(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state577(result: B8PortfolioResult429) -> RangeState385:
    if result.state == "BLOCKED":
        return RangeState385.BLOCKED
    if result.state == "MISSING_INPUT":
        return RangeState385.MISSING
    return RangeState385.MATCH if result.candidate_match is True else RangeState385.NONMATCH


def _session577(prior: B7LiquidityIngredient576) -> B7SessionIngredient574:
    settled, liquid = prior.private_prior, prior.private_liquidity
    if type(settled) is not B7SettlementIngredient575 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_577_EXACT_PREDECESSOR")
    if settled.state is not RangeState385.MATCH or liquid.candidate_match is not True:
        raise ValueError("MST_577_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B7SessionIngredient574 or session.state is not RangeState385.MATCH:
        raise ValueError("MST_577_EXACT_SESSION")
    return session


def _portfolio577(p: B7PortfolioPlan577, prior: B7LiquidityIngredient576,
                  strategy: Strategy) -> B7PortfolioIngredient577:
    if prior.state is not RangeState385.MATCH:
        return B7PortfolioIngredient577(prior.state, "LIQUIDITY_NOT_MATCHED", prior)
    session = _session577(prior)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B7RiskIngredient572 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_577_EXACT_RISK_TARGET")
    if risk.state is not RangeState385.MATCH or risk.private_reference != target.close or risk.private_entry_factor is None:
        return B7PortfolioIngredient577(RangeState385.BLOCKED, "LATER_RISK_NOT_MATCHED", prior)
    with localcontext() as ctx:
        ctx.prec = 50
        entry_cost = risk.private_entry_factor - 1
    result = cast(_Budget577, inspect_portfolio429)(
        target, p.portfolio, strategy=strategy, shares=p.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=entry_cost)
    return B7PortfolioIngredient577(_state577(result), result.reason, prior, result)


def inspect_b7_portfolio577_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B7PortfolioPlan577) -> RangeEnginePreview385:
    if type(plan) is not B7PortfolioPlan577 or type(plan.prior) is not B7LiquidityPlan576:
        raise ValueError("MST_577_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = inspect_b7_liquidity576_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    route, prior = preview.assessments[-1]
    if type(prior) is not B7LiquidityIngredient576:
        raise ValueError("MST_577_EXACT_LIQUIDITY")
    return RangeEnginePreview385(preview.assessments[:-1] + ((route, _portfolio577(plan, prior, strategy)),))

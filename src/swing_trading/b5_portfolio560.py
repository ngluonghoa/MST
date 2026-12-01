"""§560 B5 same-size hypothetical portfolio budget; no account authority."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b5_liquidity559 import B5LiquidityPlan559, B5LiquidityIngredient559, inspect_b5_liquidity559_preview
from .b5_settlement558 import B5SettlementIngredient558
from .b5_session557 import B5SessionIngredient557
from .b5_risk555 import B5RiskIngredient555
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5PortfolioPlan560:
    prior: B5LiquidityPlan559
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B5PortfolioIngredient560:
    state: RangeState385
    reason: str
    private_prior: B5LiquidityIngredient559
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget560(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state560(result: B8PortfolioResult429) -> RangeState385:
    if result.state == "BLOCKED":
        return RangeState385.BLOCKED
    if result.state == "MISSING_INPUT":
        return RangeState385.MISSING
    return RangeState385.MATCH if result.candidate_match is True else RangeState385.NONMATCH


def _session560(prior: B5LiquidityIngredient559) -> B5SessionIngredient557:
    settled, liquid = prior.private_prior, prior.private_liquidity
    if type(settled) is not B5SettlementIngredient558 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_560_EXACT_PREDECESSOR")
    if settled.state is not RangeState385.MATCH or liquid.candidate_match is not True:
        raise ValueError("MST_560_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B5SessionIngredient557 or session.state is not RangeState385.MATCH:
        raise ValueError("MST_560_EXACT_SESSION")
    return session


def _portfolio560(p: B5PortfolioPlan560, prior: B5LiquidityIngredient559,
                  strategy: Strategy) -> B5PortfolioIngredient560:
    if prior.state is not RangeState385.MATCH:
        return B5PortfolioIngredient560(prior.state, "LIQUIDITY_NOT_MATCHED", prior)
    session = _session560(prior)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B5RiskIngredient555 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_560_EXACT_RISK_TARGET")
    if risk.state is not RangeState385.MATCH or risk.private_reference != target.close or risk.private_entry_factor is None:
        return B5PortfolioIngredient560(RangeState385.BLOCKED, "LATER_RISK_NOT_MATCHED", prior)
    with localcontext() as ctx:
        ctx.prec = 50
        entry_cost = risk.private_entry_factor - 1
    result = cast(_Budget560, inspect_portfolio429)(
        target, p.portfolio, strategy=strategy, shares=p.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=entry_cost)
    return B5PortfolioIngredient560(_state560(result), result.reason, prior, result)


def inspect_b5_portfolio560_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B5PortfolioPlan560) -> RangeEnginePreview385:
    if type(plan) is not B5PortfolioPlan560 or type(plan.prior) is not B5LiquidityPlan559:
        raise ValueError("MST_560_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = inspect_b5_liquidity559_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    route, prior = preview.assessments[-1]
    if type(prior) is not B5LiquidityIngredient559:
        raise ValueError("MST_560_EXACT_LIQUIDITY")
    return RangeEnginePreview385(preview.assessments[:-1] + ((route, _portfolio560(plan, prior, strategy)),))

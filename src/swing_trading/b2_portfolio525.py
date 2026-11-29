"""§525 B2 same-size hypothetical portfolio budget; no account authority."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b2_context516 import B2Preview516
from .b2_liquidity524 import B2LiquidityPlan524, B2LiquidityIngredient524, inspect_b2_liquidity524_preview
from .b2_settlement523 import B2SettlementIngredient523
from .b2_session522 import B2SessionIngredient522
from .b2_risk520 import B2RiskIngredient520
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2PortfolioPlan525:
    prior: B2LiquidityPlan524
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B2PortfolioIngredient525:
    state: S1State439
    reason: str
    private_prior: B2LiquidityIngredient524
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget525(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state525(result: B8PortfolioResult429) -> S1State439:
    if result.state == "BLOCKED":
        return S1State439.BLOCKED
    if result.state == "MISSING_INPUT":
        return S1State439.MISSING
    return S1State439.MATCH if result.candidate_match is True else S1State439.NONMATCH


def _session525(prior: B2LiquidityIngredient524) -> B2SessionIngredient522:
    settled, liquid = prior.private_prior, prior.private_liquidity
    if type(settled) is not B2SettlementIngredient523 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_525_EXACT_PREDECESSOR")
    if settled.state is not S1State439.MATCH or liquid.candidate_match is not True:
        raise ValueError("MST_525_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B2SessionIngredient522 or session.state is not S1State439.MATCH:
        raise ValueError("MST_525_EXACT_SESSION")
    return session


def _portfolio525(p: B2PortfolioPlan525, prior: B2LiquidityIngredient524,
                  strategy: Strategy) -> B2PortfolioIngredient525:
    if prior.state is not S1State439.MATCH:
        return B2PortfolioIngredient525(prior.state, "LIQUIDITY_NOT_MATCHED", prior)
    session = _session525(prior)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B2RiskIngredient520 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_525_EXACT_RISK_TARGET")
    if risk.state is not S1State439.MATCH or risk.private_reference != target.close or risk.private_entry_factor is None:
        return B2PortfolioIngredient525(S1State439.BLOCKED, "LATER_RISK_NOT_MATCHED", prior)
    with localcontext() as ctx:
        ctx.prec = 50
        entry_cost = risk.private_entry_factor - 1
    result = cast(_Budget525, inspect_portfolio429)(
        target, p.portfolio, strategy=strategy, shares=p.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=entry_cost)
    return B2PortfolioIngredient525(_state525(result), result.reason, prior, result)


def inspect_b2_portfolio525_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B2PortfolioPlan525) -> B2Preview516:
    if type(plan) is not B2PortfolioPlan525 or type(plan.prior) is not B2LiquidityPlan524:
        raise ValueError("MST_525_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = inspect_b2_liquidity524_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    route, prior = preview.assessments[-1]
    if type(prior) is not B2LiquidityIngredient524:
        raise ValueError("MST_525_EXACT_LIQUIDITY")
    return B2Preview516(preview.assessments[:-1] + ((route, _portfolio525(plan, prior, strategy)),))

"""§568 B6 same-size hypothetical portfolio budget; no account authority."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b6_liquidity567 import B6LiquidityPlan567, B6LiquidityIngredient567, inspect_b6_liquidity567_preview
from .b6_settlement566 import B6SettlementIngredient566
from .b6_session565 import B6SessionIngredient565
from .b6_risk563 import B6RiskIngredient563
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B6PortfolioPlan568:
    prior: B6LiquidityPlan567
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B6PortfolioIngredient568:
    state: RangeState385
    reason: str
    private_prior: B6LiquidityIngredient567
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget568(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state568(result: B8PortfolioResult429) -> RangeState385:
    if result.state == "BLOCKED":
        return RangeState385.BLOCKED
    if result.state == "MISSING_INPUT":
        return RangeState385.MISSING
    return RangeState385.MATCH if result.candidate_match is True else RangeState385.NONMATCH


def _session568(prior: B6LiquidityIngredient567) -> B6SessionIngredient565:
    settled, liquid = prior.private_prior, prior.private_liquidity
    if type(settled) is not B6SettlementIngredient566 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_568_EXACT_PREDECESSOR")
    if settled.state is not RangeState385.MATCH or liquid.candidate_match is not True:
        raise ValueError("MST_568_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B6SessionIngredient565 or session.state is not RangeState385.MATCH:
        raise ValueError("MST_568_EXACT_SESSION")
    return session


def _portfolio568(p: B6PortfolioPlan568, prior: B6LiquidityIngredient567,
                  strategy: Strategy) -> B6PortfolioIngredient568:
    if prior.state is not RangeState385.MATCH:
        return B6PortfolioIngredient568(prior.state, "LIQUIDITY_NOT_MATCHED", prior)
    session = _session568(prior)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B6RiskIngredient563 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_568_EXACT_RISK_TARGET")
    if risk.state is not RangeState385.MATCH or risk.private_reference != target.close or risk.private_entry_factor is None:
        return B6PortfolioIngredient568(RangeState385.BLOCKED, "LATER_RISK_NOT_MATCHED", prior)
    with localcontext() as ctx:
        ctx.prec = 50
        entry_cost = risk.private_entry_factor - 1
    result = cast(_Budget568, inspect_portfolio429)(
        target, p.portfolio, strategy=strategy, shares=p.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=entry_cost)
    return B6PortfolioIngredient568(_state568(result), result.reason, prior, result)


def inspect_b6_portfolio568_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B6PortfolioPlan568) -> RangeEnginePreview385:
    if type(plan) is not B6PortfolioPlan568 or type(plan.prior) is not B6LiquidityPlan567:
        raise ValueError("MST_568_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = inspect_b6_liquidity567_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    route, prior = preview.assessments[-1]
    if type(prior) is not B6LiquidityIngredient567:
        raise ValueError("MST_568_EXACT_LIQUIDITY")
    return RangeEnginePreview385(preview.assessments[:-1] + ((route, _portfolio568(plan, prior, strategy)),))

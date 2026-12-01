"""§547 B4 same-size hypothetical portfolio budget; no account authority."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Callable, Protocol, cast

from .b4_liquidity546 import B4LiquidityPlan546, B4LiquidityIngredient546, inspect_b4_liquidity546_preview
from .b4_settlement545 import B4SettlementIngredient545
from .b4_session544 import B4SessionIngredient544
from .b4_risk542 import B4RiskIngredient542
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4PortfolioPlan547:
    prior: B4LiquidityPlan546
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B4PortfolioIngredient547:
    state: RangeState385
    reason: str
    private_prior: B4LiquidityIngredient546
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget547(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state547(result: B8PortfolioResult429) -> RangeState385:
    if result.state == "BLOCKED":
        return RangeState385.BLOCKED
    if result.state == "MISSING_INPUT":
        return RangeState385.MISSING
    return RangeState385.MATCH if result.candidate_match is True else RangeState385.NONMATCH


def _session547(prior: B4LiquidityIngredient546) -> B4SessionIngredient544:
    settled, liquid = prior.private_prior, prior.private_liquidity
    if type(settled) is not B4SettlementIngredient545 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_547_EXACT_PREDECESSOR")
    if settled.state is not RangeState385.MATCH or liquid.candidate_match is not True:
        raise ValueError("MST_547_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B4SessionIngredient544 or session.state is not RangeState385.MATCH:
        raise ValueError("MST_547_EXACT_SESSION")
    return session


def _portfolio547(p: B4PortfolioPlan547, prior: B4LiquidityIngredient546,
                  strategy: Strategy) -> B4PortfolioIngredient547:
    if prior.state is not RangeState385.MATCH:
        return B4PortfolioIngredient547(prior.state, "LIQUIDITY_NOT_MATCHED", prior)
    session = _session547(prior)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B4RiskIngredient542 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_547_EXACT_RISK_TARGET")
    if risk.state is not RangeState385.MATCH or risk.private_reference != target.close or risk.private_entry_factor is None:
        return B4PortfolioIngredient547(RangeState385.BLOCKED, "LATER_RISK_NOT_MATCHED", prior)
    with localcontext() as ctx:
        ctx.prec = 50
        entry_cost = risk.private_entry_factor - 1
    result = cast(_Budget547, inspect_portfolio429)(
        target, p.portfolio, strategy=strategy, shares=p.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=entry_cost)
    return B4PortfolioIngredient547(_state547(result), result.reason, prior, result)


def inspect_b4_portfolio547_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B4PortfolioPlan547) -> RangeEnginePreview385:
    if type(plan) is not B4PortfolioPlan547 or type(plan.prior) is not B4LiquidityPlan546:
        raise ValueError("MST_547_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = inspect_b4_liquidity546_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    route, prior = preview.assessments[-1]
    if type(prior) is not B4LiquidityIngredient546:
        raise ValueError("MST_547_EXACT_LIQUIDITY")
    return RangeEnginePreview385(preview.assessments[:-1] + ((route, _portfolio547(plan, prior, strategy)),))

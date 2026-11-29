"""§514 hypothetical B1 portfolio budget at the same later D1 candidate."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b1_decline499 import B1Preview499
from .b1_liquidity513 import B1LiquidityPlan513, B1LiquidityIngredient513, inspect_b1_liquidity513_preview
from .b1_settlement512 import B1SettlementIngredient512
from .b1_session511 import B1SessionIngredient511
from .b1_risk509 import B1RiskIngredient509
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, validate_portfolio429, inspect_portfolio429
from .b8_liquidity428 import B8LiquidityResult428
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B1PortfolioPlan514:
    prior: B1LiquidityPlan513
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B1PortfolioIngredient514:
    state: S1State439
    reason: str
    private_prior: B1LiquidityIngredient513
    private_portfolio: B8PortfolioResult429


class _PhaseProof(Protocol):
    @property
    def state(self) -> S1State439: ...


class _Previous(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, strategy: Strategy,
                 variant_id: str, plan: B1LiquidityPlan513) -> B1Preview499: ...


class _Budget(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PortfolioPlan429, *,
                 strategy: Strategy, shares: int, net_risk: Decimal | None,
                 buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _state514(result: B8PortfolioResult429) -> S1State439:
    if result.state == "BLOCKED":
        return S1State439.BLOCKED
    if result.state == "MISSING_INPUT":
        return S1State439.MISSING
    return S1State439.MATCH if result.candidate_match is True else S1State439.NONMATCH


def _session514(rf: B1LiquidityIngredient513) -> B1SessionIngredient511:
    settled = rf.private_prior
    liquid = rf.private_liquidity
    if type(settled) is not B1SettlementIngredient512 or type(liquid) is not B8LiquidityResult428:
        raise ValueError("MST_514_EXACT_PREDECESSOR")
    if liquid.candidate_match is not True or settled.state is not S1State439.MATCH:
        raise ValueError("MST_514_PREDECESSOR_NOT_MATCHED")
    session = settled.private_prior
    if type(session) is not B1SessionIngredient511 or session.state is not S1State439.MATCH:
        raise ValueError("MST_514_EXACT_SESSION")
    return session


def _portfolio514(rf: B1LiquidityIngredient513, plan: B1PortfolioPlan514,
                  strategy: Strategy) -> B1PortfolioIngredient514:
    session = _session514(rf)
    risk, target = session.private_risk, session.private_candidate
    if type(risk) is not B1RiskIngredient509 or type(target) is not CanonicalCandleV12:
        raise ValueError("MST_514_EXACT_RISK_TARGET")
    terms = plan.prior.prior.prior.prior.prior.risk
    result = cast(_Budget, inspect_portfolio429)(
        target, plan.portfolio, strategy=strategy, shares=plan.prior.liquidity.order_shares,
        net_risk=risk.private_net_risk, buy_fee_rate=terms.buy_fee_rate)
    return B1PortfolioIngredient514(_state514(result), result.reason, rf, result)


def inspect_b1_portfolio514_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B1PortfolioPlan514) -> B1Preview499:
    if type(plan) is not B1PortfolioPlan514 or type(plan.prior) is not B1LiquidityPlan513:
        raise ValueError("MST_514_EXACT_PRIOR")
    cast(Callable[[B8PortfolioPlan429], None], validate_portfolio429)(plan.portfolio)
    preview = cast(_Previous, inspect_b1_liquidity513_preview)(
        inputs, strategy=strategy, variant_id=variant_id, plan=plan.prior)
    a = cast(tuple[tuple[object, _PhaseProof], ...], preview.assessments)
    if len(a) != 4 or any(p.state is not S1State439.MATCH for _, p in a):
        return preview
    route, rf = a[-1]
    if type(rf) is not B1LiquidityIngredient513:
        raise ValueError("MST_514_EXACT_LIQUIDITY")
    return B1Preview499(a[:-1] + ((route, _portfolio514(rf, plan, strategy)),))

"""§515 strict B1 candidate evidence chain; no approved detector or action."""
from dataclasses import dataclass
from typing import Protocol, TypeGuard, TypeVar, cast

from .b1_decline499 import B1DeclineIngredient499, B1Preview499
from .b1_bottom500 import B1BottomIngredient500, B1SupportIngredient501
from .b1_reclaim502 import B1ReclaimIngredient502
from .b1_bos_up503 import B1BosUpIngredient503
from .b1_confirm504 import B1ConfirmIngredient504
from .b1_rf_volume505 import B1VolumeIngredient505
from .b1_market506 import B1MarketIngredient506
from .b1_market507 import B1MarketIngredient507
from .b1_major508 import B1MajorIngredient508, B1MajorPlan508
from .b1_risk509 import B1RiskIngredient509
from .b1_entry510 import B1EntryIngredient510
from .b1_session511 import B1SessionIngredient511
from .b1_settlement512 import B1SettlementIngredient512
from .b1_liquidity513 import B1LiquidityIngredient513
from .b1_portfolio514 import B1PortfolioPlan514, B1PortfolioIngredient514, inspect_b1_portfolio514_preview, _PhaseProof
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .causal_indicators import CausalIndicatorResult, IndicatorState
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12

PHASES = ("R0", "R_C", "R_E", "R_F")
_T = TypeVar("_T", bound=_PhaseProof)


@dataclass(frozen=True)
class B1StrictPlan515:
    scenario: B1PortfolioPlan514


@dataclass(frozen=True)
class B1StrictIngredient515:
    state: S1State439
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


class _Router(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, zone_id: str, strategy: Strategy,
                 variant_id: str, phase: str) -> RoutedPhaseInputs: ...


def _matched(value: object, cls: type[_T]) -> TypeGuard[_T]:
    return type(value) is cls and getattr(value, "state", None) is S1State439.MATCH


def _origin515(proof: object) -> bool:
    if not _matched(proof, B1MarketIngredient506) or proof.private_market_return is None:
        return False
    bottom = proof.private_bottom
    if not _matched(bottom, B1BottomIngredient500):
        return False
    return (bottom.private_support is not None and bottom.private_atr is not None
            and _matched(bottom.private_decline, B1DeclineIngredient499))


def _signal515(proof: object, major: bool) -> bool:
    if major:
        if not _matched(proof, B1MajorIngredient508) or proof.private_weekly_floor is None:
            return False
        proof = proof.private_rf
    if not _matched(proof, B1MarketIngredient507):
        return False
    market, volume = proof.private_market, proof.private_volume
    if not _matched(market, B1MarketIngredient506) or market.private_market_return is None:
        return False
    if not _matched(volume, B1VolumeIngredient505):
        return False
    rvol = volume.private_rvol
    return (type(rvol) is CausalIndicatorResult and rvol.state is IndicatorState.COMPUTED_UNCALIBRATED
            and rvol.value is not None and _matched(volume.private_geometry, B1ConfirmIngredient504)
            and volume.private_geometry.private_event_id is not None)


def _risk515(session: B1SessionIngredient511, major: bool) -> bool:
    risk, entry = session.private_risk, session.private_prior
    if not _matched(risk, B1RiskIngredient509) or risk.private_net_risk is None:
        return False
    if not _matched(entry, B1EntryIngredient510) or entry.private_max_entry is None:
        return False
    origin = entry.private_prior
    if not _matched(origin, B1RiskIngredient509) or origin.private_net_rr is None:
        return False
    return _signal515(origin.private_prior, major)


def _execution515(proof: B1PortfolioIngredient514, major: bool) -> bool:
    portfolio, liquid = proof.private_portfolio, proof.private_prior
    if type(portfolio) is not B8PortfolioResult429 or portfolio.candidate_match is not True:
        return False
    if not _matched(liquid, B1LiquidityIngredient513):
        return False
    liquidity, settled = liquid.private_liquidity, liquid.private_prior
    if type(liquidity) is not B8LiquidityResult428 or liquidity.candidate_match is not True:
        return False
    if not _matched(settled, B1SettlementIngredient512):
        return False
    settlement, session = settled.private_settlement, settled.private_prior
    if type(settlement) is not B8SettlementResult427 or settlement.candidate_match is not True:
        return False
    if not _matched(session, B1SessionIngredient511):
        return False
    band = session.private_band
    return (type(band) is B8PriceBandResult426 and band.candidate_match is True
            and type(session.private_candidate) is CanonicalCandleV12 and _risk515(session, major))


def _phase_complete515(phase: str, proof: object, early: str, major: bool) -> bool:
    if phase == "R0":
        return _origin515(proof)
    if phase == "R_C":
        return (_matched(proof, B1SupportIngredient501) and proof.private_distance is not None
                and _matched(proof.private_bottom, B1BottomIngredient500))
    if phase == "R_E":
        if early == "B1/E_RECLAIM":
            return _matched(proof, B1ReclaimIngredient502) and proof.private_event_id is not None
        return _matched(proof, B1BosUpIngredient503) and proof.private_event_id is not None
    return _matched(proof, B1PortfolioIngredient514) and _execution515(proof, major)


def _strict515(phase: str, proof: _PhaseProof | None, previous: bool,
               early: str, major: bool) -> B1StrictIngredient515:
    if proof is None:
        return B1StrictIngredient515(S1State439.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                     mandatory_gaps=("PLAN_" + phase,))
    if proof.state is not S1State439.MATCH:
        return B1StrictIngredient515(proof.state, "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B1StrictIngredient515(S1State439.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                     proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _phase_complete515(phase, proof, early, major):
        return B1StrictIngredient515(S1State439.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                     proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B1StrictIngredient515(S1State439.MATCH, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def _route_scope515(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id == "B1"
            and route.strategy is strategy and route.variant_id == variant)


def inspect_b1_strict515_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B1StrictPlan515) -> B1Preview499:
    if type(plan) is not B1StrictPlan515 or type(plan.scenario) is not B1PortfolioPlan514:
        raise ValueError("MST_515_EXACT_SCENARIO")
    preview = inspect_b1_portfolio514_preview(inputs, strategy=strategy, variant_id=variant_id, plan=plan.scenario)
    a = cast(tuple[tuple[RoutedPhaseInputs, _PhaseProof], ...], preview.assessments)
    if tuple(r.phase for r, _ in a) != PHASES[:len(a)]:
        raise ValueError("MST_515_PHASE_PREFIX")
    if not all(_route_scope515(r, strategy, variant_id) for r, _ in a):
        raise ValueError("MST_515_ROUTE_SCOPE")
    origin = plan.scenario.prior.prior.prior.prior.prior.prior
    major = type(origin) is B1MajorPlan508
    early = origin.early_variant if type(origin) is B1MajorPlan508 else variant_id
    return _assemble515(inputs, strategy, variant_id, a, early, major)


def _assemble515(inputs: BaselineResolvedInputs, strategy: Strategy, variant: str,
                 a: tuple[tuple[RoutedPhaseInputs, _PhaseProof], ...], early: str,
                 major: bool) -> B1Preview499:
    out = []
    previous = True
    for i, phase in enumerate(PHASES):
        proof: _PhaseProof | None
        if i < len(a):
            route, proof = a[i]
        else:
            route = cast(_Router, route_phase_inputs)(inputs, zone_id="B1", strategy=strategy,
                                                     variant_id=variant, phase=phase)
            proof = None
        result = _strict515(phase, proof, previous, early, major)
        previous = result.candidate_evidence_complete
        out.append((route, result))
    return B1Preview499(tuple(out))

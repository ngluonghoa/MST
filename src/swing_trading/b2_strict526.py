"""§526 strict B2 candidate evidence; never signal or execution authority."""
from dataclasses import dataclass
from typing import TypeGuard, TypeVar

from .b2_context516 import B2ContextIngredient516, B2PhaseProof516, B2Preview516, route516
from .b2_pullback517 import B2PullbackIngredient517
from .b2_early518 import B2EarlyIngredient518
from .b2_confirm519 import B2ConfirmIngredient519
from .b2_risk520 import B2RiskIngredient520
from .b2_entry521 import B2EntryIngredient521
from .b2_session522 import B2SessionIngredient522
from .b2_settlement523 import B2SettlementIngredient523
from .b2_liquidity524 import B2LiquidityIngredient524
from .b2_portfolio525 import B2PortfolioPlan525, B2PortfolioIngredient525, inspect_b2_portfolio525_preview
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12

PHASES526 = ("R0", "R_C", "R_E", "R_F")
_T = TypeVar("_T", bound=B2PhaseProof516)


@dataclass(frozen=True)
class B2StrictPlan526:
    scenario: B2PortfolioPlan525


@dataclass(frozen=True)
class B2StrictIngredient526:
    state: S1State439
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


def _matched526(value: object, cls: type[_T]) -> TypeGuard[_T]:
    return type(value) is cls and getattr(value, "state", None) is S1State439.MATCH


def _origin526(proof: object) -> bool:
    return (_matched526(proof, B2ContextIngredient516)
            and all(v is not None for v in (proof.private_d1_hh, proof.private_d1_hl,
                                           proof.private_support)))


def _pullback526(proof: object, origin: object) -> bool:
    return (_matched526(proof, B2PullbackIngredient517)
            and proof.private_context == origin and _origin526(origin)
            and proof.private_atr is not None and proof.private_distance is not None)


def _early526(proof: object, pullback: object) -> bool:
    return (_matched526(proof, B2EarlyIngredient518)
            and proof.private_prior == pullback
            and all(v is not None for v in (proof.private_hl, proof.private_reclaim_level,
                                           proof.private_event_id, proof.private_early_known)))


def _risk526(risk: object, early: object) -> bool:
    if not _matched526(risk, B2RiskIngredient520):
        return False
    confirm = risk.private_prior
    return (_matched526(confirm, B2ConfirmIngredient519) and confirm.private_prior == early
            and all(v is not None for v in (confirm.private_pivot, confirm.private_confirmation,
                                           confirm.private_confirmed_at))
            and all(v is not None for v in (risk.private_reference, risk.private_stop,
                risk.private_target, risk.private_atr, risk.private_net_risk,
                risk.private_net_reward, risk.private_net_rr, risk.private_entry_factor,
                risk.private_exit_factor)))


def _session526(session: object, early: object) -> bool:
    if not _matched526(session, B2SessionIngredient522):
        return False
    entry, risk, band, bar = (session.private_prior, session.private_risk,
                              session.private_band, session.private_candidate)
    if not _matched526(entry, B2EntryIngredient521) or not _risk526(entry.private_prior, early):
        return False
    if not _risk526(risk, early) or not _matched526(risk, B2RiskIngredient520):
        return False
    return (type(band) is B8PriceBandResult426 and band.candidate_match is True
            and type(bar) is CanonicalCandleV12 and risk.private_reference == bar.close
            and risk.private_prior == entry.private_prior.private_prior
            and all(v is not None for v in (entry.private_pivot, entry.private_no_chase_cap,
                                           entry.private_rr_cap, entry.private_max_entry)))


def _execution526(proof: object, early: object) -> bool:
    if not _matched526(proof, B2PortfolioIngredient525):
        return False
    budget, liquid = proof.private_portfolio, proof.private_prior
    if type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True:
        return False
    if not _matched526(liquid, B2LiquidityIngredient524):
        return False
    liquidity, settled = liquid.private_liquidity, liquid.private_prior
    if type(liquidity) is not B8LiquidityResult428 or liquidity.candidate_match is not True:
        return False
    if not _matched526(settled, B2SettlementIngredient523):
        return False
    settlement = settled.private_settlement
    return (type(settlement) is B8SettlementResult427 and settlement.candidate_match is True
            and _session526(settled.private_prior, early))


def _complete526(phase: str, proof: object, predecessor: object) -> bool:
    if phase == "R0":
        return _origin526(proof)
    if phase == "R_C":
        return _pullback526(proof, predecessor)
    if phase == "R_E":
        return _early526(proof, predecessor)
    return _execution526(proof, predecessor)


def _strict526(phase: str, proof: B2PhaseProof516 | None, previous: bool,
               predecessor: object) -> B2StrictIngredient526:
    if proof is None:
        return B2StrictIngredient526(S1State439.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                     mandatory_gaps=("PLAN_" + phase,))
    if proof.state is not S1State439.MATCH:
        return B2StrictIngredient526(proof.state, "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B2StrictIngredient526(S1State439.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                     proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _complete526(phase, proof, predecessor):
        return B2StrictIngredient526(S1State439.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                     proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B2StrictIngredient526(S1State439.MATCH, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def _scope526(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id == "B2"
            and route.strategy is strategy and route.variant_id == variant)


def _assemble526(inputs: BaselineResolvedInputs, strategy: Strategy,
                 a: tuple[tuple[RoutedPhaseInputs, B2PhaseProof516], ...]) -> B2Preview516:
    out: list[tuple[RoutedPhaseInputs, B2PhaseProof516]] = []
    previous = True
    predecessor: object = None
    for i, phase in enumerate(PHASES526):
        proof: B2PhaseProof516 | None
        if i < len(a):
            route, proof = a[i]
        else:
            route, proof = route516(inputs, strategy, phase), None
        strict = _strict526(phase, proof, previous, predecessor)
        previous = strict.candidate_evidence_complete
        predecessor = proof
        out.append((route, strict))
    return B2Preview516(tuple(out))


def inspect_b2_strict526_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B2StrictPlan526) -> B2Preview516:
    if type(plan) is not B2StrictPlan526 or type(plan.scenario) is not B2PortfolioPlan525:
        raise ValueError("MST_526_EXACT_SCENARIO")
    if variant_id != "B2/BASE":
        raise ValueError("MST_526_EXACT_VARIANT")
    a = inspect_b2_portfolio525_preview(inputs, strategy=strategy, variant_id=variant_id,
                                      plan=plan.scenario).assessments
    if tuple(r.phase for r, _ in a) != PHASES526[:len(a)]:
        raise ValueError("MST_526_PHASE_PREFIX")
    if not all(_scope526(r, strategy, variant_id) for r, _ in a):
        raise ValueError("MST_526_ROUTE_SCOPE")
    return _assemble526(inputs, strategy, a)

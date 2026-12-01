"""§548 strict B4 candidate evidence; never signal or execution authority."""
from dataclasses import dataclass
from typing import Protocol, TypeGuard, TypeVar, cast

from .b4_transition538 import B4TransitionIngredient538
from .b4_pullback539 import B4PullbackIngredient539
from .b4_early540 import B4EarlyIngredient540
from .b2_context516 import _Router516
from .b4_confirm541 import B4ConfirmIngredient541
from .b4_risk542 import B4RiskIngredient542
from .b4_entry543 import B4EntryIngredient543
from .b4_session544 import B4SessionIngredient544
from .b4_settlement545 import B4SettlementIngredient545
from .b4_liquidity546 import B4LiquidityIngredient546
from .b4_portfolio547 import B4PortfolioPlan547, B4PortfolioIngredient547, inspect_b4_portfolio547_preview
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12

class _Proof548(Protocol):
    @property
    def state(self) -> RangeState385: ...


PHASES548 = ("R0", "R_C", "R_E", "R_F")
_T = TypeVar("_T", bound=_Proof548)


@dataclass(frozen=True)
class B4StrictPlan548:
    scenario: B4PortfolioPlan547


@dataclass(frozen=True)
class B4StrictIngredient548:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


def _matched548(value: object, cls: type[_T]) -> TypeGuard[_T]:
    return type(value) is cls and getattr(value, "state", None) is RangeState385.MATCH


def _origin548(proof: object) -> bool:
    return (_matched548(proof, B4TransitionIngredient538)
            and all(v is not None for v in (proof.private_prior_bottom, proof.private_prior_lh,
                proof.private_event_id, proof.private_event_revision, proof.private_event_start,
                proof.private_event_known))
            and proof.private_prior_bottom is not None and proof.private_prior_lh is not None
            and proof.private_prior_bottom < proof.private_prior_lh)


def _pullback548(proof: object, origin: object) -> bool:
    return (_matched548(proof, B4PullbackIngredient539)
            and _matched548(origin, B4TransitionIngredient538) and _origin548(origin)
            and proof.private_prior == origin
            and proof.private_prior_bottom == origin.private_prior_bottom
            and all(v is not None for v in (proof.private_pullback_high, proof.private_pullback_low,
                proof.private_event_id, proof.private_witness_known))
            and proof.private_pullback_low is not None and origin.private_prior_bottom is not None
            and proof.private_pullback_high is not None
            and proof.private_pullback_low > origin.private_prior_bottom
            and proof.private_pullback_high > proof.private_pullback_low)


def _early548(proof: object, pullback: object, variant: str) -> bool:
    return (variant == "B4/BASE" and _matched548(pullback, B4PullbackIngredient539)
            and _matched548(proof, B4EarlyIngredient540)
            and proof.private_prior == pullback
            and all(v is not None for v in (proof.private_hl, proof.private_reclaim,
                proof.private_event_id, proof.private_known))
            and proof.private_hl == pullback.private_pullback_low)


def _risk548(risk: object, early: object) -> bool:
    if not _matched548(risk, B4RiskIngredient542):
        return False
    confirm = risk.private_prior
    return (_matched548(confirm, B4ConfirmIngredient541) and confirm.private_prior == early
            and all(v is not None for v in (confirm.private_pivot, confirm.private_confirmation,
                                           confirm.private_confirmed_at))
            and all(v is not None for v in (risk.private_reference, risk.private_stop,
                risk.private_target, risk.private_atr, risk.private_net_risk,
                risk.private_net_reward, risk.private_net_rr, risk.private_entry_factor,
                risk.private_exit_factor)))


def _session548(session: object, early: object) -> bool:
    if not _matched548(session, B4SessionIngredient544):
        return False
    entry, risk, band, bar = (session.private_prior, session.private_risk,
                              session.private_band, session.private_candidate)
    if not _matched548(entry, B4EntryIngredient543) or not _risk548(entry.private_prior, early):
        return False
    if not _risk548(risk, early) or not _matched548(risk, B4RiskIngredient542):
        return False
    return (type(band) is B8PriceBandResult426 and band.candidate_match is True
            and type(bar) is CanonicalCandleV12 and risk.private_reference == bar.close
            and risk.private_prior == entry.private_prior.private_prior
            and all(v is not None for v in (entry.private_pivot, entry.private_no_chase_cap,
                                           entry.private_rr_cap, entry.private_max_entry)))


def _execution548(proof: object, early: object) -> bool:
    if not _matched548(proof, B4PortfolioIngredient547):
        return False
    budget, liquid = proof.private_portfolio, proof.private_prior
    if type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True:
        return False
    if not _matched548(liquid, B4LiquidityIngredient546):
        return False
    liquidity, settled = liquid.private_liquidity, liquid.private_prior
    if type(liquidity) is not B8LiquidityResult428 or liquidity.candidate_match is not True:
        return False
    if not _matched548(settled, B4SettlementIngredient545):
        return False
    settlement = settled.private_settlement
    return (type(settlement) is B8SettlementResult427 and settlement.candidate_match is True
            and _session548(settled.private_prior, early))


def _complete548(phase: str, proof: object, predecessor: object, variant: str) -> bool:
    if phase == "R0":
        return _origin548(proof)
    if phase == "R_C":
        return _pullback548(proof, predecessor)
    if phase == "R_E":
        return _early548(proof, predecessor, variant)
    return _execution548(proof, predecessor)


def _strict548(phase: str, proof: _Proof548 | None, previous: bool,
               predecessor: object, variant: str) -> B4StrictIngredient548:
    if proof is None:
        return B4StrictIngredient548(RangeState385.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                     mandatory_gaps=("PLAN_" + phase,))
    if proof.state is not RangeState385.MATCH:
        return B4StrictIngredient548(proof.state, "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B4StrictIngredient548(RangeState385.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                     proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _complete548(phase, proof, predecessor, variant):
        return B4StrictIngredient548(RangeState385.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                     proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B4StrictIngredient548(RangeState385.MATCH, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def _scope548(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id == "B4"
            and route.strategy is strategy and route.variant_id == variant)


def _assemble548(inputs: BaselineResolvedInputs, strategy: Strategy, variant: str,
                 a: tuple[tuple[RoutedPhaseInputs, _Proof548], ...]) -> RangeEnginePreview385:
    out: list[tuple[RoutedPhaseInputs, _Proof548]] = []
    previous = True
    predecessor: object = None
    for i, phase in enumerate(PHASES548):
        proof: _Proof548 | None
        if i < len(a):
            route, proof = a[i]
        else:
            route, proof = cast(_Router516, route_phase_inputs)(inputs, zone_id="B4", strategy=strategy,
                variant_id=variant, phase=phase), None
        strict = _strict548(phase, proof, previous, predecessor, variant)
        previous = strict.candidate_evidence_complete
        predecessor = proof
        out.append((route, strict))
    return RangeEnginePreview385(tuple(out))


def inspect_b4_strict548_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B4StrictPlan548) -> RangeEnginePreview385:
    if type(plan) is not B4StrictPlan548 or type(plan.scenario) is not B4PortfolioPlan547:
        raise ValueError("MST_548_EXACT_SCENARIO")
    if variant_id != "B4/BASE":
        raise ValueError("MST_548_EXACT_VARIANT")
    a = inspect_b4_portfolio547_preview(inputs, strategy=strategy, variant_id=variant_id,
                                      plan=plan.scenario).assessments
    if tuple(r.phase for r, _ in a) != PHASES548[:len(a)]:
        raise ValueError("MST_548_PHASE_PREFIX")
    if not all(_scope548(r, strategy, variant_id) for r, _ in a):
        raise ValueError("MST_548_ROUTE_SCOPE")
    return _assemble548(inputs, strategy, variant_id, a)

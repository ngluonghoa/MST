"""§537 strict B3 candidate evidence; never signal or execution authority."""
from dataclasses import dataclass
from typing import Protocol, TypeGuard, TypeVar, cast

from .b3_bos_up529 import B3BosUpIngredient529
from .b3_false_break528 import B3FalseBreakIngredient528
from .b3_range527 import _Router527
from .causal_range_candidate384 import D1RangeCandidate384
from .b3_confirm530 import B3ConfirmIngredient530
from .b3_risk531 import B3RiskIngredient531
from .b3_entry532 import B3EntryIngredient532
from .b3_session533 import B3SessionIngredient533
from .b3_settlement534 import B3SettlementIngredient534
from .b3_liquidity535 import B3LiquidityIngredient535
from .b3_portfolio536 import B3PortfolioPlan536, B3PortfolioIngredient536, inspect_b3_portfolio536_preview
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeIngredient385, RangeState385
from .source_quality import CanonicalCandleV12

class _Proof537(Protocol):
    @property
    def state(self) -> RangeState385: ...


PHASES537 = ("R0", "R_C", "R_E", "R_F")
_T = TypeVar("_T", bound=_Proof537)


@dataclass(frozen=True)
class B3StrictPlan537:
    scenario: B3PortfolioPlan536


@dataclass(frozen=True)
class B3StrictIngredient537:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


def _matched537(value: object, cls: type[_T]) -> TypeGuard[_T]:
    return type(value) is cls and getattr(value, "state", None) is RangeState385.MATCH


def _origin537(proof: object) -> bool:
    if not _matched537(proof, RangeIngredient385):
        return False
    r = proof.private_range
    return (type(r) is D1RangeCandidate384 and r.lower is not None
            and r.upper is not None and r.atr is not None
            and r.lower < r.upper and r.atr > 0)


def _pullback537(proof: object, origin: object) -> bool:
    return (_matched537(proof, RangeIngredient385)
            and _matched537(origin, RangeIngredient385) and _origin537(origin)
            and proof.private_range == origin.private_range
            and proof.distance is not None and proof.near_candidate is True)


def _early537(proof: object, pullback: object, variant: str) -> bool:
    if not _matched537(pullback, RangeIngredient385):
        return False
    if variant == "B3/E_FALSE_BREAK":
        return (_matched537(proof, B3FalseBreakIngredient528)
                and proof.private_prior == pullback and proof.private_range == pullback.private_range
                and all(v is not None for v in (proof.private_event_id, proof.private_event_revision,
                    proof.private_reclaim_known, proof.private_reclaim_distance)))
    return (_matched537(proof, B3BosUpIngredient529)
            and proof.private_prior == pullback and proof.private_range == pullback.private_range
            and all(v is not None for v in (proof.private_event_id, proof.private_event_revision,
                proof.private_early_known, proof.private_micro_high)))


def _risk537(risk: object, early: object) -> bool:
    if not _matched537(risk, B3RiskIngredient531):
        return False
    confirm = risk.private_prior
    return (_matched537(confirm, B3ConfirmIngredient530) and confirm.private_prior == early
            and all(v is not None for v in (confirm.private_pivot, confirm.private_confirmation,
                                           confirm.private_confirmed_at, confirm.private_event_id,
                                           confirm.private_event_revision, confirm.private_range))
            and all(v is not None for v in (risk.private_reference, risk.private_stop,
                risk.private_target, risk.private_atr, risk.private_net_risk,
                risk.private_net_reward, risk.private_net_rr, risk.private_entry_factor,
                risk.private_exit_factor)))


def _session537(session: object, early: object) -> bool:
    if not _matched537(session, B3SessionIngredient533):
        return False
    entry, risk, band, bar = (session.private_prior, session.private_risk,
                              session.private_band, session.private_candidate)
    if not _matched537(entry, B3EntryIngredient532) or not _risk537(entry.private_prior, early):
        return False
    if not _risk537(risk, early) or not _matched537(risk, B3RiskIngredient531):
        return False
    return (type(band) is B8PriceBandResult426 and band.candidate_match is True
            and type(bar) is CanonicalCandleV12 and risk.private_reference == bar.close
            and risk.private_prior == entry.private_prior.private_prior
            and all(v is not None for v in (entry.private_pivot, entry.private_no_chase_cap,
                                           entry.private_rr_cap, entry.private_max_entry)))


def _execution537(proof: object, early: object) -> bool:
    if not _matched537(proof, B3PortfolioIngredient536):
        return False
    budget, liquid = proof.private_portfolio, proof.private_prior
    if type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True:
        return False
    if not _matched537(liquid, B3LiquidityIngredient535):
        return False
    liquidity, settled = liquid.private_liquidity, liquid.private_prior
    if type(liquidity) is not B8LiquidityResult428 or liquidity.candidate_match is not True:
        return False
    if not _matched537(settled, B3SettlementIngredient534):
        return False
    settlement = settled.private_settlement
    return (type(settlement) is B8SettlementResult427 and settlement.candidate_match is True
            and _session537(settled.private_prior, early))


def _complete537(phase: str, proof: object, predecessor: object, variant: str) -> bool:
    if phase == "R0":
        return _origin537(proof)
    if phase == "R_C":
        return _pullback537(proof, predecessor)
    if phase == "R_E":
        return _early537(proof, predecessor, variant)
    return _execution537(proof, predecessor)


def _strict537(phase: str, proof: _Proof537 | None, previous: bool,
               predecessor: object, variant: str) -> B3StrictIngredient537:
    if proof is None:
        return B3StrictIngredient537(RangeState385.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                     mandatory_gaps=("PLAN_" + phase,))
    if proof.state is not RangeState385.MATCH:
        return B3StrictIngredient537(proof.state, "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B3StrictIngredient537(RangeState385.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                     proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _complete537(phase, proof, predecessor, variant):
        return B3StrictIngredient537(RangeState385.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                     proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B3StrictIngredient537(RangeState385.MATCH, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def _scope537(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id == "B3"
            and route.strategy is strategy and route.variant_id == variant)


def _assemble537(inputs: BaselineResolvedInputs, strategy: Strategy, variant: str,
                 a: tuple[tuple[RoutedPhaseInputs, _Proof537], ...]) -> RangeEnginePreview385:
    out: list[tuple[RoutedPhaseInputs, _Proof537]] = []
    previous = True
    predecessor: object = None
    for i, phase in enumerate(PHASES537):
        proof: _Proof537 | None
        if i < len(a):
            route, proof = a[i]
        else:
            route, proof = cast(_Router527, route_phase_inputs)(inputs, zone_id="B3", strategy=strategy,
                variant_id=variant, phase=phase), None
        strict = _strict537(phase, proof, previous, predecessor, variant)
        previous = strict.candidate_evidence_complete
        predecessor = proof
        out.append((route, strict))
    return RangeEnginePreview385(tuple(out))


def inspect_b3_strict537_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B3StrictPlan537) -> RangeEnginePreview385:
    if type(plan) is not B3StrictPlan537 or type(plan.scenario) is not B3PortfolioPlan536:
        raise ValueError("MST_537_EXACT_SCENARIO")
    if variant_id not in ("B3/E_BOS_UP", "B3/E_FALSE_BREAK"):
        raise ValueError("MST_537_EXACT_VARIANT")
    a = inspect_b3_portfolio536_preview(inputs, strategy=strategy, variant_id=variant_id,
                                      plan=plan.scenario).assessments
    if tuple(r.phase for r, _ in a) != PHASES537[:len(a)]:
        raise ValueError("MST_537_PHASE_PREFIX")
    if not all(_scope537(r, strategy, variant_id) for r, _ in a):
        raise ValueError("MST_537_ROUTE_SCOPE")
    return _assemble537(inputs, strategy, variant_id, a)

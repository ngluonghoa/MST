"""§561 strict ordered B5 candidate evidence, never signal or execution authority."""
from dataclasses import dataclass
from typing import Protocol, TypeGuard, TypeVar, cast

from .b2_context516 import _Router516
from .b5_breakout549 import B5BreakoutIngredient549
from .b5_retest550 import B5RetestIngredient550
from .b5_early551 import B5EarlyIngredient551
from .b5_support552 import B5SupportIngredient552
from .b5_confirm553 import B5ConfirmIngredient553
from .b5_volume554 import B5VolumeIngredient554
from .b5_risk555 import B5RiskIngredient555
from .b5_entry556 import B5EntryIngredient556
from .b5_session557 import B5SessionIngredient557
from .b5_settlement558 import B5SettlementIngredient558
from .b5_liquidity559 import B5LiquidityIngredient559
from .b5_portfolio560 import B5PortfolioPlan560, B5PortfolioIngredient560, inspect_b5_portfolio560_preview
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .causal_indicators import IndicatorState, CausalIndicatorResult
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .s6_breakout479 import S6Ingredient479
from .source_quality import CanonicalCandleV12


class _Proof561(Protocol):
    @property
    def state(self) -> RangeState385: ...


PHASES561 = ("R0", "R_C", "R_E", "R_F")
_T = TypeVar("_T", bound=_Proof561)


@dataclass(frozen=True)
class B5StrictPlan561:
    scenario: B5PortfolioPlan560


@dataclass(frozen=True)
class B5StrictIngredient561:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


def _matched561(value: object, cls: type[_T]) -> TypeGuard[_T]:
    return type(value) is cls and getattr(value, "state", None) is RangeState385.MATCH


def _origin561(proof: object) -> bool:
    if not _matched561(proof, B5BreakoutIngredient549):
        return False
    o = proof.private_origin
    return (type(o) is S6Ingredient479 and o.state is S1State439.MATCH
            and o.private_pivot is not None and o.private_pivot > 0
            and all(v is not None for v in (o.private_event_id, o.private_event_start, o.private_event_known)))


def _retest561(proof: object, origin: object) -> bool:
    return (_matched561(proof, B5RetestIngredient550)
            and _matched561(origin, B5BreakoutIngredient549) and _origin561(origin)
            and proof.private_prior == origin
            and proof.private_pivot == origin.private_origin.private_pivot
            and all(v is not None for v in (proof.private_sessions, proof.private_distance_atr,
                proof.private_close_distance_atr, proof.private_target))
            and type(proof.private_target) is CanonicalCandleV12)


def _early561(proof: object, retest: object, variant: str) -> bool:
    return (variant in ("B5/E_RECLAIM", "B5/E_FAILED_BREAK")
            and _matched561(retest, B5RetestIngredient550)
            and _matched561(proof, B5EarlyIngredient551)
            and proof.private_prior == retest
            and proof.private_pivot == retest.private_pivot
            and all(v is not None for v in (proof.private_reclaim, proof.private_event_id, proof.private_known)))


def _support561(proof: object, early: object) -> bool:
    return (_matched561(proof, B5SupportIngredient552)
            and _matched561(early, B5EarlyIngredient551)
            and proof.private_prior == early
            and proof.private_pivot == early.private_pivot
            and type(proof.private_support_bar) is CanonicalCandleV12
            and proof.private_support_known is not None
            and proof.private_support_known == proof.private_support_bar.verified_at_utc)


def _volume561(proof: object, early: object) -> bool:
    if not _matched561(proof, B5VolumeIngredient554):
        return False
    c, v = proof.private_prior, proof.private_rvol
    return (_matched561(c, B5ConfirmIngredient553) and _support561(c.private_prior, early)
            and all(x is not None for x in (c.private_pivot, c.private_confirmation, c.private_confirmed_at))
            and type(c.private_candidate) is CanonicalCandleV12
            and type(proof.private_volume_bar) is CanonicalCandleV12
            and type(v) is CausalIndicatorResult and v.state is IndicatorState.COMPUTED_UNCALIBRATED
            and v.value is not None)


def _risk561(risk: object, early: object) -> bool:
    return (_matched561(risk, B5RiskIngredient555) and _volume561(risk.private_prior, early)
            and all(v is not None for v in (risk.private_reference, risk.private_stop,
                risk.private_target, risk.private_atr, risk.private_net_risk,
                risk.private_net_reward, risk.private_net_rr, risk.private_entry_factor,
                risk.private_exit_factor)))


def _session561(session: object, early: object) -> bool:
    if not _matched561(session, B5SessionIngredient557):
        return False
    entry, risk, band, bar = (session.private_prior, session.private_risk,
                              session.private_band, session.private_candidate)
    if not _matched561(entry, B5EntryIngredient556) or not _risk561(entry.private_prior, early):
        return False
    if not _risk561(risk, early) or not _matched561(risk, B5RiskIngredient555):
        return False
    origin = entry.private_prior
    volume = origin.private_prior.private_volume_bar
    return (type(band) is B8PriceBandResult426 and band.candidate_match is True
            and type(bar) is CanonicalCandleV12 and risk.private_reference == bar.close
            and type(volume) is CanonicalCandleV12 and origin.private_reference == volume.close
            and risk.private_prior == origin.private_prior
            and entry.private_pivot == origin.private_prior.private_prior.private_pivot
            and all(v is not None for v in (entry.private_pivot, entry.private_no_chase_cap,
                                           entry.private_rr_cap, entry.private_max_entry)))


def _execution561(proof: object, early: object) -> bool:
    if not _matched561(proof, B5PortfolioIngredient560):
        return False
    budget, liquid = proof.private_portfolio, proof.private_prior
    if type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True:
        return False
    if not _matched561(liquid, B5LiquidityIngredient559):
        return False
    liquidity, settled = liquid.private_liquidity, liquid.private_prior
    if type(liquidity) is not B8LiquidityResult428 or liquidity.candidate_match is not True:
        return False
    if not _matched561(settled, B5SettlementIngredient558):
        return False
    settlement = settled.private_settlement
    return (type(settlement) is B8SettlementResult427 and settlement.candidate_match is True
            and _session561(settled.private_prior, early))


def _complete561(phase: str, proof: object, predecessor: object, variant: str) -> bool:
    if phase == "R0":
        return _origin561(proof)
    if phase == "R_C":
        return _retest561(proof, predecessor)
    if phase == "R_E":
        return _early561(proof, predecessor, variant)
    return _execution561(proof, predecessor)


def _strict561(phase: str, proof: _Proof561 | None, previous: bool,
               predecessor: object, variant: str) -> B5StrictIngredient561:
    if proof is None:
        return B5StrictIngredient561(RangeState385.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                     mandatory_gaps=("PLAN_" + phase,))
    if proof.state is not RangeState385.MATCH:
        return B5StrictIngredient561(proof.state, "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B5StrictIngredient561(RangeState385.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                     proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _complete561(phase, proof, predecessor, variant):
        return B5StrictIngredient561(RangeState385.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                     proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B5StrictIngredient561(RangeState385.MATCH, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def _scope561(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id == "B5"
            and route.strategy is strategy and route.variant_id == variant)


def _assemble561(inputs: BaselineResolvedInputs, strategy: Strategy, variant: str,
                 a: tuple[tuple[RoutedPhaseInputs, _Proof561], ...]) -> RangeEnginePreview385:
    out: list[tuple[RoutedPhaseInputs, _Proof561]] = []
    previous = True
    predecessor: object = None
    for i, phase in enumerate(PHASES561):
        proof: _Proof561 | None
        if i < len(a):
            route, proof = a[i]
        else:
            route, proof = cast(_Router516, route_phase_inputs)(inputs, zone_id="B5", strategy=strategy,
                variant_id=variant, phase=phase), None
        strict = _strict561(phase, proof, previous, predecessor, variant)
        previous = strict.candidate_evidence_complete
        predecessor = proof
        out.append((route, strict))
    return RangeEnginePreview385(tuple(out))


def inspect_b5_strict561_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B5StrictPlan561) -> RangeEnginePreview385:
    if type(plan) is not B5StrictPlan561 or type(plan.scenario) is not B5PortfolioPlan560:
        raise ValueError("MST_561_EXACT_SCENARIO")
    if variant_id not in ("B5/E_RECLAIM", "B5/E_FAILED_BREAK"):
        raise ValueError("MST_561_EXACT_VARIANT")
    a = inspect_b5_portfolio560_preview(inputs, strategy=strategy, variant_id=variant_id,
                                      plan=plan.scenario).assessments
    if tuple(r.phase for r, _ in a) != PHASES561[:len(a)]:
        raise ValueError("MST_561_PHASE_PREFIX")
    if not all(_scope561(r, strategy, variant_id) for r, _ in a):
        raise ValueError("MST_561_ROUTE_SCOPE")
    return _assemble561(inputs, strategy, variant_id, a)

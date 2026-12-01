"""§569 strict B6 ordered candidate evidence; no source or action approval."""
from dataclasses import dataclass
from typing import cast

from .b2_context516 import _Router516
from .b6_baseline_preview387 import B6Ingredient387, B6State387
from .b6_entry564 import B6EntryIngredient564
from .b6_liquidity567 import B6LiquidityIngredient567
from .b6_portfolio568 import B6PortfolioPlan568, B6PortfolioIngredient568, inspect_b6_portfolio568_preview
from .b6_risk563 import B6RiskIngredient563
from .b6_session565 import B6SessionIngredient565
from .b6_settlement566 import B6SettlementIngredient566
from .b6_volume562 import B6VolumeIngredient562
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .causal_compression_candidate395 import CompressionCandidate395
from .causal_compression_pivot402 import CompressionPivotCandidate402
from .causal_contraction_candidate386 import ContractionCandidate386
from .causal_indicators import CausalIndicatorResult, IndicatorState
from .causal_range_percentile397 import RangePercentileCandidate397
from .causal_volume_dryup399 import DryUpCandidate399
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


PHASES569 = ("R0", "R_C", "R_E", "R_F")
VARIANTS569 = ("B6/C_TWO_CONTRACTIONS", "B6/C_COMPRESSION")


@dataclass(frozen=True)
class B6StrictPlan569:
    scenario: B6PortfolioPlan568


@dataclass(frozen=True)
class B6StrictIngredient569:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str, ...] = ()


def _matched569(value: object, cls: type) -> bool:
    return type(value) is cls and getattr(value, "state", None) is RangeState385.MATCH


def _context569(proof: B6Ingredient387, variant: str) -> bool:
    reason = ("PRIOR_D1_RISE_AND_CONTRACTION_PIVOTS_ONLY" if variant == VARIANTS569[0]
              else "PRIOR_D1_RISE_AND_COMPRESSION_UPPER_PIVOT_ONLY")
    return proof.state is B6State387.MATCH and proof.reason == reason


def _compression569(proof: B6Ingredient387) -> bool:
    c, p, d = cast(CompressionCandidate395 | RangePercentileCandidate397, proof.compression), proof.upper_pivot, proof.dryup
    return (type(c) in (CompressionCandidate395, RangePercentileCandidate397)
            and c.at_or_below is True and c.reference_threshold_percent is not None and type(p) is CompressionPivotCandidate402
            and p.upper_boundary is True and p.pivot is not None
            and p.pivot.pivot_price is not None and type(d) is DryUpCandidate399
            and d.at_or_below is True and d.mean_ratio is not None)


def _base569(proof: B6Ingredient387, variant: str) -> bool:
    if proof.state is not B6State387.MATCH:
        return False
    if variant == VARIANTS569[0]:
        c = proof.contraction
        return (type(c) is ContractionCandidate386
                and c.reason == "PULLBACK_DEPTH_GEOMETRY_ONLY" and c.trailing_contractions >= 2)
    return _compression569(proof)


def _early569(proof: B6Ingredient387) -> bool:
    return (proof.state is B6State387.DISTANCE and proof.approach is True
            and proof.distance is not None and proof.distance >= 0)


def _risk569(risk: B6RiskIngredient563) -> bool:
    v = risk.private_prior
    return (_matched569(risk, B6RiskIngredient563) and _matched569(v, B6VolumeIngredient562)
            and type(v.private_prior) is B6Ingredient387
            and v.private_prior.state is B6State387.MATCH
            and type(v.private_rvol) is CausalIndicatorResult
            and v.private_rvol.state is IndicatorState.COMPUTED_UNCALIBRATED
            and v.private_rvol.value is not None and type(v.private_volume_bar) is CanonicalCandleV12
            and v.private_prior.rvol == v.private_rvol
            and all(x is not None for x in (risk.private_reference, risk.private_stop, risk.private_target,
                risk.private_atr, risk.private_net_risk, risk.private_net_reward, risk.private_net_rr,
                risk.private_entry_factor, risk.private_exit_factor, risk.private_upper_pivot,
                risk.private_base_floor)))


def _session569(s: B6SessionIngredient565) -> bool:
    e, r, b, bar = s.private_prior, s.private_risk, s.private_band, s.private_candidate
    if type(e) is not B6EntryIngredient564 or type(r) is not B6RiskIngredient563:
        return False
    orig = e.private_prior
    if type(orig) is not B6RiskIngredient563 or not _risk569(orig) or not _risk569(r):
        return False
    v = orig.private_prior.private_volume_bar
    return (_matched569(s, B6SessionIngredient565) and _matched569(e, B6EntryIngredient564)
            and type(b) is B8PriceBandResult426 and b.candidate_match is True
            and type(bar) is CanonicalCandleV12 and type(v) is CanonicalCandleV12
            and orig.private_reference == v.close and r.private_reference == bar.close
            and r.private_prior == orig.private_prior and e.private_pivot == orig.private_upper_pivot
            and r.private_upper_pivot == orig.private_upper_pivot
            and r.private_base_floor == orig.private_base_floor and r.private_stop == orig.private_stop
            and r.private_target == orig.private_target and v.verified_at_utc is not None and v.verified_at_utc < bar.market_bar_key.bar_start_utc
            and e.private_max_entry is not None and bar.close <= e.private_max_entry
            and e.private_no_chase_cap is not None and e.private_rr_cap is not None
            and e.private_max_entry == min(e.private_no_chase_cap, e.private_rr_cap))


def _execution569(proof: B6PortfolioIngredient568) -> bool:
    liquid, budget = proof.private_prior, proof.private_portfolio
    if (not _matched569(proof, B6PortfolioIngredient568)
            or type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True
            or type(liquid) is not B6LiquidityIngredient567 or not _matched569(liquid, B6LiquidityIngredient567)):
        return False
    settled, l = liquid.private_prior, liquid.private_liquidity
    if (type(l) is not B8LiquidityResult428 or l.candidate_match is not True
            or type(settled) is not B6SettlementIngredient566 or not _matched569(settled, B6SettlementIngredient566)):
        return False
    s, witness = settled.private_prior, settled.private_settlement
    return (type(witness) is B8SettlementResult427 and witness.candidate_match is True
            and type(s) is B6SessionIngredient565 and _session569(s))


def _scope569(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    if type(route) is not RoutedPhaseInputs or route.zone_id != "B6":
        return False
    if route.strategy is not strategy or route.variant_id != variant:
        return False
    if route.phase == "R0":
        return route.selected_frame is Timeframe.D1
    if route.phase == "R_F":
        return route.selected_frame in (Timeframe.D1, Timeframe.H1)
    return True


def _complete569(phase: str, proof: object, variant: str) -> bool:
    if phase == "R_F":
        return type(proof) is B6PortfolioIngredient568 and _execution569(proof)
    if type(proof) is not B6Ingredient387:
        return False
    if phase == "R0":
        return _context569(proof, variant)
    if phase == "R_C":
        return _base569(proof, variant)
    return _early569(proof)


def _strict569(phase: str, proof: object | None, previous: bool, variant: str) -> B6StrictIngredient569:
    if proof is None:
        return B6StrictIngredient569(RangeState385.MISSING, "EXPLICIT_PHASE_EVIDENCE_MISSING",
                                      mandatory_gaps=("PLAN_" + phase,))
    state = getattr(proof, "state", None)
    if type(state) not in (B6State387, RangeState385):
        return B6StrictIngredient569(RangeState385.BLOCKED, "INVALID_TYPED_PHASE_PROOF", proof)
    # R_E is deliberately a distance-only candidate in the inherited B6 geometry.
    expected = RangeState385.DISTANCE if phase == "R_E" else RangeState385.MATCH
    if RangeState385(cast(B6State387 | RangeState385, state).value) is not expected:
        return B6StrictIngredient569(RangeState385(cast(B6State387 | RangeState385, state).value), "PRIOR_CANDIDATE_NOT_MATCHED", proof)
    if not previous:
        return B6StrictIngredient569(RangeState385.BLOCKED, "PRIOR_STRICT_PHASE_INCOMPLETE",
                                      proof, mandatory_gaps=("PRIOR_PHASE",))
    if not _complete569(phase, proof, variant):
        return B6StrictIngredient569(RangeState385.MISSING, "MANDATORY_PHASE_EVIDENCE_INCOMPLETE",
                                      proof, mandatory_gaps=("EVIDENCE_" + phase,))
    return B6StrictIngredient569(expected, "STRICT_CANDIDATE_EVIDENCE_ONLY", proof, True)


def inspect_b6_strict569_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B6StrictPlan569) -> RangeEnginePreview385:
    if type(plan) is not B6StrictPlan569 or type(plan.scenario) is not B6PortfolioPlan568:
        raise ValueError("MST_569_EXACT_SCENARIO")
    if variant_id not in VARIANTS569:
        raise ValueError("MST_569_EXACT_VARIANT")
    a = inspect_b6_portfolio568_preview(inputs, strategy=strategy, variant_id=variant_id,
                                       plan=plan.scenario).assessments
    phases = tuple(route.phase for route, _ in a)
    if phases != tuple(p for p in PHASES569 if p in phases):
        raise ValueError("MST_569_PHASE_ORDER")
    if not all(_scope569(route, strategy, variant_id) for route, _ in a):
        raise ValueError("MST_569_ROUTE_SCOPE")
    prior_complete = True
    by_phase = {route.phase: (route, proof) for route, proof in a}
    out = []
    for phase in PHASES569:
        if phase in by_phase:
            route, proof = by_phase[phase]
        else:
            route = cast(_Router516, route_phase_inputs)(inputs, zone_id="B6",
                strategy=strategy, variant_id=variant_id, phase=phase)
            proof = None
        strict = _strict569(phase, proof, prior_complete, variant_id)
        prior_complete = strict.candidate_evidence_complete
        out.append((route, strict))
    return RangeEnginePreview385(tuple(out))

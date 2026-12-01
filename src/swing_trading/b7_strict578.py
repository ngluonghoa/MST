"""§578 B7 strict SHORT candidate chain, independent SWING diagnostics."""
from dataclasses import dataclass
from typing import cast

from .b2_context516 import _Router516
from .b7_bound570 import B7BoundIngredient570
from .b7_market571 import B7MarketIngredient571
from .b7_risk572 import B7RiskIngredient572
from .b7_entry573 import B7EntryIngredient573
from .b7_session574 import B7SessionIngredient574
from .b7_settlement575 import B7SettlementIngredient575
from .b7_liquidity576 import B7LiquidityIngredient576
from .b7_portfolio577 import B7PortfolioPlan577, B7PortfolioIngredient577, inspect_b7_portfolio577_preview
from .b7_support_preview409 import B7SupportIngredient409, B7SupportState409
from .b1_market506 import B1MarketIngredient506
from .b8_price_band426 import B8PriceBandResult426
from .b8_settlement427 import B8SettlementResult427
from .b8_liquidity428 import B8LiquidityResult428
from .b8_portfolio429 import B8PortfolioResult429
from .contracts import Strategy
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs, route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


PHASES578=("R0","R_C","R_E","R_F")
VARIANTS578=("B7/E_RECLAIM","B7/E_CHOCH")


@dataclass(frozen=True)
class B7StrictPlan578:
    scenario: B7PortfolioPlan577


@dataclass(frozen=True)
class B7StrictIngredient578:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str,...] = ()


def _matched578(value: object, cls: type) -> bool:
    return type(value) is cls and getattr(value,"state",None) is RangeState385.MATCH


def _market578(proof: object) -> B7MarketIngredient571 | None:
    value=proof
    for cls in (B7PortfolioIngredient577,B7LiquidityIngredient576,B7SettlementIngredient575,
                B7SessionIngredient574,B7EntryIngredient573,B7RiskIngredient572):
        if type(value) is not cls:
            return None
        value=getattr(value,"private_prior",None)
    return value if type(value) is B7MarketIngredient571 else None


def _context578(proof: B7SupportIngredient409, market: B7MarketIngredient571 | None) -> bool:
    if market is None:
        return False
    m=market.private_r0_market
    return (proof.state is B7SupportState409.MATCH and proof.reason=="D1_PAIRED_FALLING_GEOMETRY_ONLY"
            and type(m) is B1MarketIngredient506 and m.state is S1State439.MATCH
            and m.private_bottom==market.private_prior and m.private_market_return is not None)


def _support578(proof: B7SupportIngredient409, bound: B7BoundIngredient570 | None) -> bool:
    return (bound is not None and bound.private_rc==proof and proof.state is B7SupportState409.DISTANCE
            and proof.near_candidate is True and proof.distance_atr is not None
            and proof.private_support is not None and proof.private_atr is not None)


def _early578(proof: B7SupportIngredient409, bound: B7BoundIngredient570 | None, variant: str) -> bool:
    reason="SAME_SUPPORT_CLOSED_RECLAIM_GEOMETRY_ONLY" if variant==VARIANTS578[0] else "PRIOR_LH_LL_AND_CLOSED_MICRO_HIGH_CROSS_ONLY"
    return (bound is not None and bound.private_early==proof and proof.state is B7SupportState409.MATCH
            and proof.reason==reason and type(bound.private_early_bar) is CanonicalCandleV12)


def _risk578(r: B7RiskIngredient572) -> bool:
    m=r.private_prior
    if not _matched578(r,B7RiskIngredient572) or not _matched578(m,B7MarketIngredient571):
        return False
    b=m.private_prior
    return (_matched578(b,B7BoundIngredient570) and type(b.private_rf_bar) is CanonicalCandleV12
            and type(m.private_rf_market) is B1MarketIngredient506
            and m.private_rf_market.state is S1State439.MATCH
            and m.private_rf_market.private_bottom==b and m.private_rf_market.private_market_return is not None
            and b.private_prior.reason=="SUPPLIED_D1_WINDOW_SEQUENCE_ONLY"
            and b.private_pivot==r.private_upper_pivot and b.private_floor==r.private_base_floor
            and all(x is not None for x in (r.private_reference,r.private_stop,r.private_target,
                r.private_atr,r.private_net_risk,r.private_net_reward,r.private_net_rr,
                r.private_entry_factor,r.private_exit_factor)))


def _session578(s: B7SessionIngredient574) -> bool:
    e,r,band,bar=s.private_prior,s.private_risk,s.private_band,s.private_candidate
    if not _matched578(s,B7SessionIngredient574) or type(e) is not B7EntryIngredient573 or type(r) is not B7RiskIngredient572:
        return False
    orig=e.private_prior
    if type(orig) is not B7RiskIngredient572 or not _risk578(orig) or not _risk578(r):
        return False
    b=orig.private_prior.private_prior.private_rf_bar
    return (_matched578(e,B7EntryIngredient573) and type(band) is B8PriceBandResult426
            and band.candidate_match is True and type(bar) is CanonicalCandleV12
            and type(b) is CanonicalCandleV12 and b.verified_at_utc is not None
            and b.verified_at_utc<bar.market_bar_key.bar_start_utc
            and orig.private_reference==b.close and r.private_reference==bar.close
            and r.private_prior==orig.private_prior and r.private_stop==orig.private_stop
            and r.private_target==orig.private_target and e.private_pivot==orig.private_upper_pivot
            and r.private_upper_pivot==orig.private_upper_pivot and r.private_base_floor==orig.private_base_floor
            and e.private_max_entry is not None and bar.close<=e.private_max_entry
            and e.private_no_chase_cap is not None and e.private_rr_cap is not None
            and e.private_max_entry==min(e.private_no_chase_cap,e.private_rr_cap))


def _execution578(proof: B7PortfolioIngredient577) -> bool:
    liquid,budget=proof.private_prior,proof.private_portfolio
    if not _matched578(proof,B7PortfolioIngredient577) or type(budget) is not B8PortfolioResult429 or budget.candidate_match is not True:
        return False
    if type(liquid) is not B7LiquidityIngredient576 or not _matched578(liquid,B7LiquidityIngredient576):
        return False
    settled,l=liquid.private_prior,liquid.private_liquidity
    if type(l) is not B8LiquidityResult428 or l.candidate_match is not True or type(settled) is not B7SettlementIngredient575:
        return False
    if not _matched578(settled,B7SettlementIngredient575):
        return False
    s,w=settled.private_prior,settled.private_settlement
    return (type(w) is B8SettlementResult427 and w.candidate_match is True
            and type(s) is B7SessionIngredient574 and _session578(s))


def _complete578(phase: str, proof: object, market: B7MarketIngredient571 | None, variant: str) -> bool:
    if phase=="R_F":
        return type(proof) is B7PortfolioIngredient577 and _execution578(proof)
    if type(proof) is not B7SupportIngredient409:
        return False
    if phase=="R0":
        return _context578(proof,market)
    bound=market.private_prior if market is not None and type(market.private_prior) is B7BoundIngredient570 else None
    if phase=="R_C":
        return _support578(proof,bound)
    return _early578(proof,bound,variant)


def _strict578(phase: str, proof: object | None, previous: bool, market: B7MarketIngredient571 | None,
               variant: str, strategy: Strategy) -> B7StrictIngredient578:
    if proof is None:
        return B7StrictIngredient578(RangeState385.MISSING,"EXPLICIT_PHASE_EVIDENCE_MISSING",mandatory_gaps=("PLAN_"+phase,))
    state=getattr(proof,"state",None)
    if type(state) not in (B7SupportState409,RangeState385):
        return B7StrictIngredient578(RangeState385.BLOCKED,"INVALID_TYPED_PHASE_PROOF",proof)
    expected=RangeState385.DISTANCE if phase=="R_C" else RangeState385.MATCH
    if RangeState385(cast(B7SupportState409 | RangeState385, state).value) is not expected:
        return B7StrictIngredient578(RangeState385(cast(B7SupportState409 | RangeState385, state).value),"PRIOR_CANDIDATE_NOT_MATCHED",proof)
    if not previous:
        return B7StrictIngredient578(RangeState385.BLOCKED,"PRIOR_STRICT_PHASE_INCOMPLETE",proof,mandatory_gaps=("PRIOR_PHASE",))
    if not _complete578(phase,proof,market,variant):
        return B7StrictIngredient578(RangeState385.MISSING,"MANDATORY_PHASE_EVIDENCE_INCOMPLETE",proof,mandatory_gaps=("EVIDENCE_"+phase,))
    if phase=="R_F" and strategy is not Strategy.SHORT:
        return B7StrictIngredient578(RangeState385.BLOCKED,"B7_SHORT_ONLY_CANDIDATE_SCOPE",proof,mandatory_gaps=("SHORT_STRATEGY",))
    return B7StrictIngredient578(expected,"STRICT_CANDIDATE_EVIDENCE_ONLY",proof,True)


def _scope578(route: RoutedPhaseInputs, strategy: Strategy, variant: str) -> bool:
    return (type(route) is RoutedPhaseInputs and route.zone_id=="B7" and route.strategy is strategy
            and route.variant_id==variant and (route.phase!="R_F" or route.selected_frame in (Timeframe.H1,Timeframe.M15)))


def inspect_b7_strict578_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B7StrictPlan578) -> RangeEnginePreview385:
    if type(plan) is not B7StrictPlan578 or type(plan.scenario) is not B7PortfolioPlan577:
        raise ValueError("MST_578_EXACT_SCENARIO")
    if variant_id not in VARIANTS578:
        raise ValueError("MST_578_EXACT_VARIANT")
    a=inspect_b7_portfolio577_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.scenario).assessments
    phases=tuple(r.phase for r,_ in a)
    if phases!=tuple(p for p in PHASES578 if p in phases):
        raise ValueError("MST_578_PHASE_ORDER")
    if not all(_scope578(r,strategy,variant_id) for r,_ in a):
        raise ValueError("MST_578_ROUTE_SCOPE")
    by_phase={r.phase:(r,p) for r,p in a}
    market=_market578(by_phase["R_F"][1]) if "R_F" in by_phase else None
    previous=True
    out=[]
    for phase in PHASES578:
        if phase in by_phase:
            route,proof=by_phase[phase]
        else:
            route=cast(_Router516,route_phase_inputs)(inputs,zone_id="B7",
                    strategy=strategy,variant_id=variant_id,phase=phase)
            proof=None
        strict=_strict578(phase,proof,previous,market,variant_id,strategy)
        previous=strict.candidate_evidence_complete
        out.append((route,strict))
    return RangeEnginePreview385(tuple(out))

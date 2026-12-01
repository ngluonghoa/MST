"""Fail-closed signal engine plus §375 opt-in baseline preview dispatcher.

The existing legacy API stays available and all actual SignalDecision values
remain UNVERIFIED. The new path is private, deterministic and does not call
providers, cache, UI publisher, broker, or an approved detector.
"""
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal

from .contracts import (
    DecisionStatus, Strategy, SignalDecision, ZONE_IDS, evaluate_unimplemented_zones,
)
from .private_multitf_readiness import BaselineResolvedInputs
from .market_data import Timeframe
from .causal_structure_geometry import TiePolicy
from .feature_engine460 import inspect_current_d1_context
from .structural_phase_evidence import ROUTES, inspect_routed_phase_bos
from .b2s2_swing_evidence215 import (
    B2S2BaselinePreview371, B2S2PreviewPlan371, inspect_b2s2_baseline_preview,
)
from .b5_formula_geometry import (
    B5RetestPlan372, B5RFPlan373, B5RFVolumePlan373, B5RFPreview373,
    inspect_b5_baseline_confirmation,
)
from .s7_retest_evidence import (
    S7BaselinePreview374, S7OriginPlan374, S7MicroPlan374, inspect_s7_baseline_preview,
)
from .range_baseline_preview385 import RangeEnginePlan385, RangeEnginePreview385, inspect_routed_range_preview
from .b3_range527 import B3RangePlan527, inspect_b3_range527_preview
from .b3_false_break528 import B3FalseBreakPlan528, inspect_b3_false_break528_preview
from .b3_bos_up529 import B3BosUpPlan529, inspect_b3_bos_up529_preview
from .b3_confirm530 import B3ConfirmPlan530, inspect_b3_confirm530_preview
from .b3_risk531 import B3RiskPlan531, inspect_b3_risk531_preview
from .b3_entry532 import B3EntryPlan532, inspect_b3_entry532_preview
from .b3_session533 import B3SessionPlan533, inspect_b3_session533_preview
from .b3_settlement534 import B3SettlementPlan534, inspect_b3_settlement534_preview
from .b3_liquidity535 import B3LiquidityPlan535, inspect_b3_liquidity535_preview
from .b3_portfolio536 import B3PortfolioPlan536, inspect_b3_portfolio536_preview
from .b3_strict537 import B3StrictPlan537, inspect_b3_strict537_preview
from .b4_transition538 import B4TransitionPlan538, inspect_b4_transition538_preview
from .b4_pullback539 import B4PullbackPlan539, inspect_b4_pullback539_preview
from .b4_early540 import B4EarlyPlan540, inspect_b4_early540_preview
from .b4_confirm541 import B4ConfirmPlan541, inspect_b4_confirm541_preview
from .b4_risk542 import B4RiskPlan542, inspect_b4_risk542_preview
from .b4_entry543 import B4EntryPlan543, inspect_b4_entry543_preview
from .b4_session544 import B4SessionPlan544, inspect_b4_session544_preview
from .b4_settlement545 import B4SettlementPlan545, inspect_b4_settlement545_preview
from .b4_liquidity546 import B4LiquidityPlan546, inspect_b4_liquidity546_preview
from .b4_portfolio547 import B4PortfolioPlan547, inspect_b4_portfolio547_preview
from .b4_strict548 import B4StrictPlan548, inspect_b4_strict548_preview
from .b5_breakout549 import B5BreakoutPlan549, inspect_b5_breakout549_preview
from .b5_retest550 import B5RetestPlan550, inspect_b5_retest550_preview
from .b5_early551 import B5EarlyPlan551, inspect_b5_early551_preview
from .b5_support552 import B5SupportPlan552, inspect_b5_support552_preview
from .b5_confirm553 import B5ConfirmPlan553, inspect_b5_confirm553_preview
from .b5_volume554 import B5VolumePlan554, inspect_b5_volume554_preview
from .b5_risk555 import B5RiskPlan555, inspect_b5_risk555_preview
from .b5_entry556 import B5EntryPlan556, inspect_b5_entry556_preview
from .b5_session557 import B5SessionPlan557, inspect_b5_session557_preview
from .b5_settlement558 import B5SettlementPlan558, inspect_b5_settlement558_preview
from .b5_liquidity559 import B5LiquidityPlan559, inspect_b5_liquidity559_preview
from .b5_portfolio560 import B5PortfolioPlan560, inspect_b5_portfolio560_preview
from .b5_strict561 import B5StrictPlan561, inspect_b5_strict561_preview
from .s4_rejection467 import S4RejectionPlan467, inspect_s4_rejection_preview, S4FalseBreakPlan468, inspect_s4_false_break_preview, S4BosDownPlan469, inspect_s4_bos_down_preview, S4ConfirmPlan470, inspect_s4_confirm_preview
from .s4_holdings471 import S4HoldingsPlan471, inspect_s4_holdings_preview, S4StrictPlan472, inspect_s4_strict_preview
from .s5_transition473 import S5TransitionPlan473,S5Preview473,inspect_s5_transition_preview,S5RallyPlan474,inspect_s5_rally_preview,S5EarlyPlan475,inspect_s5_early_preview,S5ConfirmPlan476,inspect_s5_confirm_preview
from .s5_holdings477 import S5HoldingsPlan477,inspect_s5_holdings_preview,S5StrictPlan478,inspect_s5_strict_preview
from .s6_breakout479 import S6BreakoutPlan479,S6Preview479,inspect_s6_breakout_preview,S6FailurePlan480,inspect_s6_failure_preview,S6EarlyPlan481,inspect_s6_early_preview,S6ConfirmPlan482,inspect_s6_confirm_preview
from .s7_breakdown486 import S7BreakdownPlan486,S7Preview486,inspect_s7_breakdown_preview,S7RetestPlan487,inspect_s7_retest487_preview,S7EarlyPlan488,inspect_s7_early488_preview,S7ConfirmPlan489,inspect_s7_confirm489_preview
from .s8_context492 import S8ContextPlan492,S8Preview492,inspect_s8_context492_preview,S8ExhaustionPlan493,inspect_s8_exhaustion493_preview,S8EarlyPlan494,inspect_s8_early494_preview,S8ConfirmPlan495,inspect_s8_confirm495_preview
from .s8_rf_volume496 import S8VolumePlan496,inspect_s8_volume496_preview
from .s8_holdings497 import S8HoldingsPlan497,inspect_s8_holdings497_preview,S8StrictPlan498,inspect_s8_strict498_preview
from .s7_holdings490 import S7HoldingsPlan490,inspect_s7_holdings490_preview,S7StrictPlan491,inspect_s7_strict491_preview
from .s6_rf_volume483 import S6VolumePlan483,inspect_s6_volume_preview
from .s6_holdings484 import S6HoldingsPlan484,inspect_s6_holdings_preview,S6StrictPlan485,inspect_s6_strict_preview
from .b6_strict569 import B6StrictPlan569, inspect_b6_strict569_preview
from .b6_portfolio568 import B6PortfolioPlan568, inspect_b6_portfolio568_preview
from .b6_liquidity567 import B6LiquidityPlan567, inspect_b6_liquidity567_preview
from .b6_settlement566 import B6SettlementPlan566, inspect_b6_settlement566_preview
from .b6_session565 import B6SessionPlan565, inspect_b6_session565_preview
from .b6_entry564 import B6EntryPlan564, inspect_b6_entry564_preview
from .b6_risk563 import B6RiskPlan563, inspect_b6_risk563_preview
from .b6_volume562 import B6VolumePlan562, inspect_b6_volume562_preview
from .b6_baseline_preview387 import (B6EnginePlan387, B6EnginePreview387, B6CompressionPlan396,
                                     inspect_b6_baseline_preview, inspect_b6_compression_preview)
from .b7_bound570 import B7BoundPlan570, inspect_b7_bound570_preview
from .b7_market571 import B7MarketPlan571, inspect_b7_market571_preview
from .b7_risk572 import B7RiskPlan572, inspect_b7_risk572_preview
from .b7_entry573 import B7EntryPlan573, inspect_b7_entry573_preview
from .b7_session574 import B7SessionPlan574, inspect_b7_session574_preview
from .b7_settlement575 import B7SettlementPlan575, inspect_b7_settlement575_preview
from .b7_liquidity576 import B7LiquidityPlan576, inspect_b7_liquidity576_preview
from .b7_portfolio577 import B7PortfolioPlan577, inspect_b7_portfolio577_preview
from .b7_strict578 import B7StrictPlan578, inspect_b7_strict578_preview
from .b7_support_preview409 import B7SupportPlan409, B7SupportPreview409, inspect_b7_support_preview
from .b8_base_preview415 import B8BasePlan415, B8Preview415, inspect_b8_preview
from .b8_causal_execution579 import B8BoundPlan579, inspect_b8_bound579_preview, B8MarketPlan580, inspect_b8_market580_preview, B8RiskPlan581, inspect_b8_risk581_preview, B8EntryPlan582, inspect_b8_entry582_preview, B8SessionPlan583, inspect_b8_session583_preview, B8GridPlan584, inspect_b8_grid584_preview, B8LaterSettlementPlan585, inspect_b8_settlement585_preview, B8LaterLiquidityPlan586, inspect_b8_liquidity586_preview, B8LaterPortfolioPlan587, inspect_b8_portfolio587_preview, B8StrictPlan588, inspect_b8_strict588_preview
from .s1_context_preview439 import S1ContextPlan439, S1Preview439, inspect_s1_preview
from .b1_decline499 import B1DeclinePlan499,B1Preview499,inspect_b1_decline499_preview
from .b1_bottom500 import B1BottomPlan500,inspect_b1_bottom500_preview,B1SupportPlan501,inspect_b1_support501_preview
from .b1_reclaim502 import B1ReclaimPlan502,inspect_b1_reclaim502_preview
from .b1_bos_up503 import B1BosUpPlan503,inspect_b1_bos_up503_preview
from .b1_confirm504 import B1ConfirmPlan504,inspect_b1_confirm504_preview
from .b1_rf_volume505 import B1VolumePlan505,inspect_b1_volume505_preview
from .b1_market506 import B1MarketPlan506,inspect_b1_market506_preview
from .b1_market507 import B1MarketPlan507,inspect_b1_market507_preview
from .b1_major508 import B1MajorPlan508,inspect_b1_major508_preview
from .b1_risk509 import B1RiskPlan509,inspect_b1_risk509_preview
from .b1_entry510 import B1EntryPlan510,inspect_b1_entry510_preview
from .b1_session511 import B1SessionPlan511,inspect_b1_session511_preview
from .b1_settlement512 import B1SettlementPlan512,inspect_b1_settlement512_preview
from .b1_liquidity513 import B1LiquidityPlan513,inspect_b1_liquidity513_preview
from .b1_portfolio514 import B1PortfolioPlan514,inspect_b1_portfolio514_preview
from .b1_strict515 import B1StrictPlan515,inspect_b1_strict515_preview
from .b2_context516 import B2ContextPlan516,B2Preview516,inspect_b2_context516_preview
from .b2_pullback517 import B2PullbackPlan517,inspect_b2_pullback517_preview
from .b2_early518 import B2EarlyPlan518,inspect_b2_early518_preview
from .b2_confirm519 import B2ConfirmPlan519,inspect_b2_confirm519_preview
from .b2_risk520 import B2RiskPlan520,inspect_b2_risk520_preview
from .b2_entry521 import B2EntryPlan521,inspect_b2_entry521_preview
from .b2_session522 import B2SessionPlan522,inspect_b2_session522_preview
from .b2_settlement523 import B2SettlementPlan523,inspect_b2_settlement523_preview
from .b2_liquidity524 import B2LiquidityPlan524,inspect_b2_liquidity524_preview
from .b2_portfolio525 import B2PortfolioPlan525,inspect_b2_portfolio525_preview
from .b2_strict526 import B2StrictPlan526,inspect_b2_strict526_preview
from .s2_context448 import S2ContextPlan448, S2Preview448, inspect_s2_preview
from .s3_context454 import S3ContextPlan454, S3Preview454, inspect_s3_preview
from .s3_tp458 import S3TPPlan458, inspect_s3_tp_preview
from .s3_tp_event463 import S3TPEventPlan463, inspect_s3_tp_event_preview, S3TPConfirmPlan464, inspect_s3_tp_confirm_preview
from .s3_holdings465 import S3HoldingsPlan465, inspect_s3_holdings_preview, S3StrictPlan466, inspect_s3_strict_preview
from .zone_manifest_v03 import MANIFESTS

PREVIEW_ZONES = ("B2", "B5", "S2", "S7")
STRUCTURAL_PREVIEW_ZONES = tuple(z for z in ZONE_IDS if any(k[0] == z for k in ROUTES))


@dataclass(frozen=True)
class B5EnginePlan375:
    retest: B5RetestPlan372
    rf: B5RFPlan373
    volume: B5RFVolumePlan373 | None = None


@dataclass(frozen=True)
class S7EnginePlan375:
    origin: S7OriginPlan374
    micro: S7MicroPlan374 | None = None


@dataclass(frozen=True)
class StructuralPhasePlan376:
    phase: str
    timeframe: Timeframe
    breakout_index: int
    pivot_index: int
    left_count: int
    right_count: int
    atr_start: int
    atr_stop: int
    tie_policy: TiePolicy
    candidate_epsilon: Decimal | None


@dataclass(frozen=True)
class StructuralEnginePlan376:
    phases: tuple[StructuralPhasePlan376, ...]


@dataclass(frozen=True)
class StructuralEnginePreview376:
    zone_id: str
    strategy: Strategy
    variant_id: str
    as_of_utc: datetime
    assessments: tuple

    @property
    def status(self):
        return DecisionStatus.UNVERIFIED

    @property
    def action_eligible(self):
        return False


@dataclass(frozen=True)
class BaselinePreviewRequest375:
    zone_id: str
    strategy: Strategy
    variant_id: str
    plan: B2S2PreviewPlan371 | B5EnginePlan375 | S7EnginePlan375 | StructuralEnginePlan376 | RangeEnginePlan385 | B6EnginePlan387 | B6CompressionPlan396 | B6VolumePlan562 | B6RiskPlan563 | B6EntryPlan564 | B6SessionPlan565 | B6SettlementPlan566 | B6LiquidityPlan567 | B6PortfolioPlan568 | B6StrictPlan569 | B7SupportPlan409 | B7BoundPlan570 | B7MarketPlan571 | B7RiskPlan572 | B7EntryPlan573 | B7SessionPlan574 | B7SettlementPlan575 | B7LiquidityPlan576 | B7PortfolioPlan577 | B7StrictPlan578 | B8BasePlan415 | B8BoundPlan579 | B8MarketPlan580 | B8RiskPlan581 | B8EntryPlan582 | B8SessionPlan583 | B8GridPlan584 | B8LaterSettlementPlan585 | B8LaterLiquidityPlan586 | B8LaterPortfolioPlan587 | B8StrictPlan588 | S1ContextPlan439 | S2ContextPlan448 | S3ContextPlan454 | S3TPPlan458 | S3TPEventPlan463 | S3TPConfirmPlan464 | S3HoldingsPlan465 | S3StrictPlan466 | S4RejectionPlan467 | S4FalseBreakPlan468 | S4BosDownPlan469 | S4ConfirmPlan470 | S4HoldingsPlan471 | S4StrictPlan472 | S5TransitionPlan473 | S5RallyPlan474 | S5EarlyPlan475 | S5ConfirmPlan476 | S5HoldingsPlan477 | S5StrictPlan478 | S6BreakoutPlan479 | S6FailurePlan480 | S6EarlyPlan481 | S6ConfirmPlan482 | S6VolumePlan483 | S6HoldingsPlan484 | S6StrictPlan485 | S7BreakdownPlan486 | S7RetestPlan487 | S7EarlyPlan488 | S7ConfirmPlan489 | S7HoldingsPlan490 | S7StrictPlan491 | S8ContextPlan492 | S8ExhaustionPlan493 | S8EarlyPlan494 | S8ConfirmPlan495 | S8VolumePlan496 | S8HoldingsPlan497 | S8StrictPlan498 | B1DeclinePlan499 | B1BottomPlan500 | B1SupportPlan501 | B1ReclaimPlan502 | B1BosUpPlan503 | B1ConfirmPlan504 | B1VolumePlan505 | B1MarketPlan506 | B1MarketPlan507 | B1MajorPlan508 | B1RiskPlan509 | B1EntryPlan510 | B1SessionPlan511 | B1SettlementPlan512 | B1LiquidityPlan513 | B1PortfolioPlan514 | B1StrictPlan515 | B2ContextPlan516 | B2PullbackPlan517 | B2EarlyPlan518 | B2ConfirmPlan519 | B2RiskPlan520 | B2EntryPlan521 | B2SessionPlan522 | B2SettlementPlan523 | B2LiquidityPlan524 | B2PortfolioPlan525 | B2StrictPlan526 | B3RangePlan527 | B3FalseBreakPlan528 | B3BosUpPlan529 | B3ConfirmPlan530 | B3RiskPlan531 | B3EntryPlan532 | B3SessionPlan533 | B3SettlementPlan534 | B3LiquidityPlan535 | B3PortfolioPlan536 | B3StrictPlan537 | B4TransitionPlan538 | B4PullbackPlan539 | B4EarlyPlan540 | B4ConfirmPlan541 | B4RiskPlan542 | B4EntryPlan543 | B4SessionPlan544 | B4SettlementPlan545 | B4LiquidityPlan546 | B4PortfolioPlan547 | B4StrictPlan548 | B5BreakoutPlan549 | B5RetestPlan550 | B5EarlyPlan551 | B5SupportPlan552 | B5ConfirmPlan553 | B5VolumePlan554 | B5RiskPlan555 | B5EntryPlan556 | B5SessionPlan557 | B5SettlementPlan558 | B5LiquidityPlan559 | B5PortfolioPlan560 | B5StrictPlan561


@dataclass(frozen=True)
class BaselineZonePreview375:
    decision: SignalDecision
    variant_id: str | None
    reason: str
    private_preview: object | None


@dataclass(frozen=True)
class BaselineEnginePreview375:
    as_of_utc: datetime
    rows: tuple[BaselineZonePreview375, ...]

    @property
    def publication_state(self):
        return "INCOMPLETE_REPORT"

    @property
    def decision(self):
        return "NO_TRADE"

    def safe_summary(self):
        """No source rows, symbols, prices, candidate parameters or raw IDs."""
        return {
            "schema": "mst.private.baseline_engine_preview.v0.1",
            "as_of_utc": self.as_of_utc.isoformat(),
            "zones": [{
                "zone_id": r.decision.zone_id, "strategy": r.decision.strategy.value,
                "status": r.decision.status.value, "variant_id": r.variant_id,
                "reason": r.reason, "preview_present": r.private_preview is not None,
                "structural_preview_supported": r.decision.zone_id in STRUCTURAL_PREVIEW_ZONES,
            } for r in self.rows],
            "publication_state": self.publication_state, "decision": self.decision,
            "source_released": False, "detector_parity_verified": False, "trade_orders": 0,
        }


    def safe_phase_summary(self):
        """Separate redacted contract; legacy summary and decisions unchanged."""
        summary = self.safe_summary()
        summary["schema"] = "mst.private.baseline_engine_phase_preview.v0.1"
        for output, row in zip(summary["zones"], self.rows):
            output["phases"] = _phase_rows377(row)
        return summary



_PHASES377 = ("R0", "R_C", "R_E", "R_F")
_GEOMETRY377 = {
    "BLOCKED": "BLOCKED",
    "MISSING_INPUT": "MISSING_INPUT",
    "GEOMETRY_MATCH_UNVERIFIED": "GEOMETRY_MATCH_ONLY",
    "GEOMETRY_NONMATCH_UNVERIFIED": "GEOMETRY_NONMATCH_ONLY",
    "CROSS_GEOMETRY_UNVERIFIED": "GEOMETRY_MATCH_ONLY",
    "NONCROSS_GEOMETRY_ONLY": "GEOMETRY_NONMATCH_ONLY",
    "CAUSAL_DISTANCE_UNCALIBRATED": "DISTANCE_ONLY",
    "RAW_RETEST_UNCALIBRATED": "CHAIN_GEOMETRY_ONLY",
    "RAW_CONFIRMATION_UNCALIBRATED": "CHAIN_GEOMETRY_ONLY",
}


def _route_input_state377(route):
    if route is None:
        return "NOT_ROUTED"
    if any(x.startswith("MISSING_") for x in route.unresolved):
        return "MISSING_REQUIRED_INPUT"
    if any(x.startswith(("UNRESOLVED_REVISION_", "LOCAL_PREREQUISITES_INCOMPLETE_"))
           for x in route.unresolved):
        return "BLOCKED_REQUIRED_INPUT"
    return "REQUIREMENTS_PENDING"


def _pair_states377(preview):
    return {r.phase: (r, _GEOMETRY377.get(e.state.value, "BLOCKED"))
            for r, e in preview.assessments}


def _b5_states377(preview):
    base = _GEOMETRY377.get(preview.retest.state.value, "BLOCKED")
    # The retest result is combined R0/RC/RE geometry, not three phase passes.
    if base == "GEOMETRY_NONMATCH_ONLY":
        base = "CHAIN_NONMATCH_ONLY"
    return dict([(r.phase, (r, base)) for r in preview.retest.routed_phases]
                + [("R_F", (preview.routed_rf,
                            _GEOMETRY377.get(preview.state.value, "BLOCKED")))])


def _s7_retest_state377(retest):
    if retest is None:
        return "MISSING_INPUT"
    return "CHAIN_GEOMETRY_ONLY" if retest.retest_preview_id is not None else "BLOCKED"


def _s7_early_state377(early):
    if early is None:
        return "NOT_EVALUATED"
    if early.shape_observed is True:
        return "GEOMETRY_MATCH_ONLY"
    if early.shape_observed is False:
        return "GEOMETRY_NONMATCH_ONLY"
    return "BLOCKED"


def _s7_rf_state377(preview):
    if preview.variant_id == "S7/F_CONTINUATION":
        return "SPEC_PENDING"
    if preview.confirmation is None:
        return "MISSING_INPUT" if preview.reason == "MICRO_INPUT_MISSING" else "NOT_EVALUATED"
    return ("CHAIN_GEOMETRY_ONLY" if preview.confirmation.confirmation_preview_id is not None
            else "BLOCKED")


def _s7_states377(preview):
    base = _s7_retest_state377(preview.retest)
    states = (base, base, _s7_early_state377(preview.early), _s7_rf_state377(preview))
    return {r.phase: (r, state) for r, state in zip(preview.routed_phases, states)}


def _preview_states377(preview):
    if type(preview) in (B2S2BaselinePreview371, StructuralEnginePreview376, RangeEnginePreview385, B6EnginePreview387, B7SupportPreview409, B8Preview415, S1Preview439, S2Preview448, S3Preview454, S5Preview473, S6Preview479, S7Preview486, S8Preview492, B1Preview499, B2Preview516):
        return _pair_states377(preview)
    if type(preview) is B5RFPreview373:
        return _b5_states377(preview)
    if type(preview) is S7BaselinePreview374:
        return _s7_states377(preview)
    if preview is not None:
        raise RuntimeError("MST_377_UNKNOWN_PREVIEW_TYPE")
    return {}


def _phase_rows377(row):
    states = _preview_states377(row.private_preview)
    default = "NOT_REQUESTED" if row.private_preview is not None else "NOT_CONFIGURED"
    if row.reason == "PREVIEW_REJECTED_UNVERIFIED":
        default = "CONFIG_REJECTED"
    return [_phase_row377(p, *states.get(p, (None, default))) for p in _PHASES377]


def _phase_row377(phase, route, state):
    inputs = _route_input_state377(route)
    if state == "BLOCKED" and inputs == "MISSING_REQUIRED_INPUT":
        state = "MISSING_INPUT"
    return {"phase": phase, "ingredient_state": state, "input_state": inputs,
            "phase_verified": False, "action_eligible": False}


def _request_supported376(request):
    if type(request) is not BaselinePreviewRequest375:
        return False
    if type(request.zone_id) is not str or type(request.strategy) is not Strategy:
        return False
    if type(request.plan) in (B6EnginePlan387, B6CompressionPlan396, B6VolumePlan562, B6RiskPlan563, B6EntryPlan564, B6SessionPlan565, B6SettlementPlan566, B6LiquidityPlan567, B6PortfolioPlan568, B6StrictPlan569):
        return request.zone_id == "B6"
    if type(request.plan) in (S3ContextPlan454, S3TPPlan458, S3TPEventPlan463, S3TPConfirmPlan464, S3HoldingsPlan465, S3StrictPlan466):
        return request.zone_id == "S3"
    if type(request.plan) in (B2ContextPlan516,B2PullbackPlan517,B2EarlyPlan518,B2ConfirmPlan519,B2RiskPlan520,B2EntryPlan521,B2SessionPlan522,B2SettlementPlan523,B2LiquidityPlan524,B2PortfolioPlan525,B2StrictPlan526):
        return request.zone_id == "B2"
    if type(request.plan) is S2ContextPlan448:
        return request.zone_id == "S2"
    if type(request.plan) in (B1DeclinePlan499,B1BottomPlan500,B1SupportPlan501,B1ReclaimPlan502,B1BosUpPlan503,B1ConfirmPlan504,B1VolumePlan505,B1MarketPlan506,B1MarketPlan507,B1MajorPlan508,B1RiskPlan509,B1EntryPlan510,B1SessionPlan511,B1SettlementPlan512,B1LiquidityPlan513,B1PortfolioPlan514,B1StrictPlan515):
        return request.zone_id == "B1"
    if type(request.plan) is S1ContextPlan439:
        return request.zone_id == "S1"
    if type(request.plan) in (B8BasePlan415, B8BoundPlan579, B8MarketPlan580, B8RiskPlan581, B8EntryPlan582, B8SessionPlan583, B8GridPlan584, B8LaterSettlementPlan585, B8LaterLiquidityPlan586, B8LaterPortfolioPlan587, B8StrictPlan588):
        return request.zone_id == "B8"
    if type(request.plan) in (B7SupportPlan409, B7BoundPlan570, B7MarketPlan571, B7RiskPlan572, B7EntryPlan573, B7SessionPlan574, B7SettlementPlan575, B7LiquidityPlan576, B7PortfolioPlan577, B7StrictPlan578):
        return request.zone_id == "B7"
    if type(request.plan) in (S8ContextPlan492,S8ExhaustionPlan493,S8EarlyPlan494,S8ConfirmPlan495,S8VolumePlan496,S8HoldingsPlan497,S8StrictPlan498):
        return request.zone_id == "S8"
    if type(request.plan) in (S7BreakdownPlan486,S7RetestPlan487,S7EarlyPlan488,S7ConfirmPlan489,S7HoldingsPlan490,S7StrictPlan491):
        return request.zone_id == "S7"
    if type(request.plan) in (S6BreakoutPlan479,S6FailurePlan480,S6EarlyPlan481,S6ConfirmPlan482,S6VolumePlan483,S6HoldingsPlan484,S6StrictPlan485):
        return request.zone_id == "S6"
    if type(request.plan) in (S5TransitionPlan473,S5RallyPlan474,S5EarlyPlan475,S5ConfirmPlan476,S5HoldingsPlan477,S5StrictPlan478):
        return request.zone_id == "S5"
    if type(request.plan) in (S4RejectionPlan467, S4FalseBreakPlan468, S4BosDownPlan469, S4ConfirmPlan470, S4HoldingsPlan471, S4StrictPlan472):
        return request.zone_id == "S4"
    if type(request.plan) in (B5BreakoutPlan549, B5RetestPlan550, B5EarlyPlan551, B5SupportPlan552, B5ConfirmPlan553, B5VolumePlan554, B5RiskPlan555, B5EntryPlan556, B5SessionPlan557, B5SettlementPlan558, B5LiquidityPlan559, B5PortfolioPlan560, B5StrictPlan561):
        return request.zone_id == "B5"
    if type(request.plan) in (B4TransitionPlan538, B4PullbackPlan539, B4EarlyPlan540, B4ConfirmPlan541, B4RiskPlan542, B4EntryPlan543, B4SessionPlan544, B4SettlementPlan545, B4LiquidityPlan546, B4PortfolioPlan547, B4StrictPlan548):
        return request.zone_id == "B4"
    if type(request.plan) in (B3RangePlan527, B3FalseBreakPlan528, B3BosUpPlan529, B3ConfirmPlan530, B3RiskPlan531, B3EntryPlan532, B3SessionPlan533, B3SettlementPlan534, B3LiquidityPlan535, B3PortfolioPlan536, B3StrictPlan537):
        return request.zone_id == "B3"
    if type(request.plan) is RangeEnginePlan385:
        return request.zone_id in ("B3", "S4")
    if request.zone_id in PREVIEW_ZONES:
        return True
    return (type(request.plan) is StructuralEnginePlan376
            and request.zone_id in STRUCTURAL_PREVIEW_ZONES)


def _request_index375(requests):
    if type(requests) is not tuple or len(requests) > 32:
        raise ValueError("MST_375_BOUNDED_REQUEST_TUPLE")
    indexed = {}
    for request in requests:
        if not _request_supported376(request):
            raise ValueError("MST_375_UNSUPPORTED_REQUEST")
        key = (request.zone_id, request.strategy)
        if key in indexed:
            raise ValueError("MST_375_DUPLICATE_ZONE_STRATEGY")
        indexed[key] = request
    return indexed


def _structural376(inputs, request):
    phases = request.plan.phases
    if (type(phases) is not tuple or not 1 <= len(phases) <= 2
            or any(type(p) is not StructuralPhasePlan376 for p in phases)):
        raise ValueError("MST_376_EXPLICIT_PHASE_TUPLE")
    names = tuple(p.phase for p in phases)
    if names not in (("R_E",), ("R_F",), ("R_E", "R_F")):
        raise ValueError("MST_376_DUPLICATE_OR_UNORDERED_PHASE")
    scope = dict(zone_id=request.zone_id, strategy=request.strategy,
                 variant_id=request.variant_id)
    for plan in phases:
        route = ROUTES.get((request.zone_id, request.variant_id, plan.phase))
        if route is None or type(plan.timeframe) is not Timeframe or plan.timeframe not in route[1]:
            raise ValueError("MST_376_EXACT_STRUCTURAL_ROUTE_REQUIRED")
    assessments = tuple(inspect_routed_phase_bos(inputs, **scope, **asdict(plan))
                        for plan in phases)
    return StructuralEnginePreview376(request.zone_id, request.strategy,
                                      request.variant_id, inputs.as_of_utc, assessments)


def _dispatch375(inputs, request):
    zone, strategy, variant, plan = (
        request.zone_id, request.strategy, request.variant_id, request.plan)
    if type(variant) is not str or variant not in MANIFESTS[zone].variants:
        raise ValueError("MST_375_VARIANT_INVALID")
    if type(plan) is S3StrictPlan466:
        return inspect_s3_strict_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S3HoldingsPlan465:
        return inspect_s3_holdings_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S3TPConfirmPlan464:
        return inspect_s3_tp_confirm_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S3TPEventPlan463:
        return inspect_s3_tp_event_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S3TPPlan458:
        return inspect_s3_tp_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S3ContextPlan454:
        return inspect_s3_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S2ContextPlan448:
        return inspect_s2_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B2StrictPlan526:
        return inspect_b2_strict526_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2PortfolioPlan525:
        return inspect_b2_portfolio525_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2LiquidityPlan524:
        return inspect_b2_liquidity524_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2SettlementPlan523:
        return inspect_b2_settlement523_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2SessionPlan522:
        return inspect_b2_session522_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2EntryPlan521:
        return inspect_b2_entry521_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2RiskPlan520:
        return inspect_b2_risk520_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2ConfirmPlan519:
        return inspect_b2_confirm519_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2EarlyPlan518:
        return inspect_b2_early518_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2PullbackPlan517:
        return inspect_b2_pullback517_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B2ContextPlan516:
        return inspect_b2_context516_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1StrictPlan515:
        return inspect_b1_strict515_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1PortfolioPlan514:
        return inspect_b1_portfolio514_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1LiquidityPlan513:
        return inspect_b1_liquidity513_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1SettlementPlan512:
        return inspect_b1_settlement512_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1SessionPlan511:
        return inspect_b1_session511_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1EntryPlan510:
        return inspect_b1_entry510_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1RiskPlan509:
        return inspect_b1_risk509_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1MajorPlan508:
        return inspect_b1_major508_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1MarketPlan507:
        return inspect_b1_market507_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1MarketPlan506:
        return inspect_b1_market506_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1VolumePlan505:
        return inspect_b1_volume505_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1ConfirmPlan504:
        return inspect_b1_confirm504_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1BosUpPlan503:
        return inspect_b1_bos_up503_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1ReclaimPlan502:
        return inspect_b1_reclaim502_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1SupportPlan501:
        return inspect_b1_support501_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1BottomPlan500:
        return inspect_b1_bottom500_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B1DeclinePlan499:
        return inspect_b1_decline499_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S1ContextPlan439:
        return inspect_s1_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8BasePlan415:
        return inspect_b8_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8BoundPlan579:
        return inspect_b8_bound579_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8MarketPlan580:
        return inspect_b8_market580_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8RiskPlan581:
        return inspect_b8_risk581_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8EntryPlan582:
        return inspect_b8_entry582_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8SessionPlan583:
        return inspect_b8_session583_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8GridPlan584:
        return inspect_b8_grid584_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8LaterSettlementPlan585:
        return inspect_b8_settlement585_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8LaterLiquidityPlan586:
        return inspect_b8_liquidity586_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8LaterPortfolioPlan587:
        return inspect_b8_portfolio587_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B8StrictPlan588:
        return inspect_b8_strict588_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7BoundPlan570:
        return inspect_b7_bound570_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7MarketPlan571:
        return inspect_b7_market571_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7RiskPlan572:
        return inspect_b7_risk572_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7EntryPlan573:
        return inspect_b7_entry573_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7SessionPlan574:
        return inspect_b7_session574_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7SettlementPlan575:
        return inspect_b7_settlement575_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7LiquidityPlan576:
        return inspect_b7_liquidity576_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7PortfolioPlan577:
        return inspect_b7_portfolio577_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7StrictPlan578:
        return inspect_b7_strict578_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B7SupportPlan409:
        return inspect_b7_support_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6StrictPlan569:
        return inspect_b6_strict569_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6PortfolioPlan568:
        return inspect_b6_portfolio568_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6LiquidityPlan567:
        return inspect_b6_liquidity567_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6SettlementPlan566:
        return inspect_b6_settlement566_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6SessionPlan565:
        return inspect_b6_session565_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6EntryPlan564:
        return inspect_b6_entry564_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6RiskPlan563:
        return inspect_b6_risk563_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6VolumePlan562:
        return inspect_b6_volume562_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6CompressionPlan396:
        return inspect_b6_compression_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B6EnginePlan387:
        return inspect_b6_baseline_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is S8StrictPlan498:
        return inspect_s8_strict498_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8HoldingsPlan497:
        return inspect_s8_holdings497_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8VolumePlan496:
        return inspect_s8_volume496_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8ConfirmPlan495:
        return inspect_s8_confirm495_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8EarlyPlan494:
        return inspect_s8_early494_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8ExhaustionPlan493:
        return inspect_s8_exhaustion493_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S8ContextPlan492:
        return inspect_s8_context492_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7StrictPlan491:
        return inspect_s7_strict491_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7HoldingsPlan490:
        return inspect_s7_holdings490_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7ConfirmPlan489:
        return inspect_s7_confirm489_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7EarlyPlan488:
        return inspect_s7_early488_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7RetestPlan487:
        return inspect_s7_retest487_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S7BreakdownPlan486:
        return inspect_s7_breakdown_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6StrictPlan485:
        return inspect_s6_strict_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6HoldingsPlan484:
        return inspect_s6_holdings_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6VolumePlan483:
        return inspect_s6_volume_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6ConfirmPlan482:
        return inspect_s6_confirm_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6EarlyPlan481:
        return inspect_s6_early_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6FailurePlan480:
        return inspect_s6_failure_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S6BreakoutPlan479:
        return inspect_s6_breakout_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5StrictPlan478:
        return inspect_s5_strict_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5HoldingsPlan477:
        return inspect_s5_holdings_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5ConfirmPlan476:
        return inspect_s5_confirm_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5EarlyPlan475:
        return inspect_s5_early_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5RallyPlan474:
        return inspect_s5_rally_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S5TransitionPlan473:
        return inspect_s5_transition_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4StrictPlan472:
        return inspect_s4_strict_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4HoldingsPlan471:
        return inspect_s4_holdings_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4ConfirmPlan470:
        return inspect_s4_confirm_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4BosDownPlan469:
        return inspect_s4_bos_down_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4FalseBreakPlan468:
        return inspect_s4_false_break_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is S4RejectionPlan467:
        return inspect_s4_rejection_preview(inputs,strategy=strategy,variant_id=variant,plan=plan)
    if type(plan) is B5StrictPlan561:
        return inspect_b5_strict561_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5PortfolioPlan560:
        return inspect_b5_portfolio560_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5LiquidityPlan559:
        return inspect_b5_liquidity559_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5SettlementPlan558:
        return inspect_b5_settlement558_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5SessionPlan557:
        return inspect_b5_session557_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5EntryPlan556:
        return inspect_b5_entry556_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5RiskPlan555:
        return inspect_b5_risk555_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5VolumePlan554:
        return inspect_b5_volume554_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5ConfirmPlan553:
        return inspect_b5_confirm553_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5SupportPlan552:
        return inspect_b5_support552_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5EarlyPlan551:
        return inspect_b5_early551_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5RetestPlan550:
        return inspect_b5_retest550_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B5BreakoutPlan549:
        return inspect_b5_breakout549_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4StrictPlan548:
        return inspect_b4_strict548_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4PortfolioPlan547:
        return inspect_b4_portfolio547_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4LiquidityPlan546:
        return inspect_b4_liquidity546_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4SettlementPlan545:
        return inspect_b4_settlement545_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4SessionPlan544:
        return inspect_b4_session544_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4EntryPlan543:
        return inspect_b4_entry543_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4RiskPlan542:
        return inspect_b4_risk542_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4ConfirmPlan541:
        return inspect_b4_confirm541_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4EarlyPlan540:
        return inspect_b4_early540_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4PullbackPlan539:
        return inspect_b4_pullback539_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B4TransitionPlan538:
        return inspect_b4_transition538_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3StrictPlan537:
        return inspect_b3_strict537_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3PortfolioPlan536:
        return inspect_b3_portfolio536_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3LiquidityPlan535:
        return inspect_b3_liquidity535_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3SettlementPlan534:
        return inspect_b3_settlement534_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3SessionPlan533:
        return inspect_b3_session533_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3EntryPlan532:
        return inspect_b3_entry532_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3RiskPlan531:
        return inspect_b3_risk531_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3ConfirmPlan530:
        return inspect_b3_confirm530_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3BosUpPlan529:
        return inspect_b3_bos_up529_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3FalseBreakPlan528:
        return inspect_b3_false_break528_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is B3RangePlan527:
        return inspect_b3_range527_preview(inputs, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is RangeEnginePlan385:
        return inspect_routed_range_preview(inputs, zone_id=zone, strategy=strategy, variant_id=variant, plan=plan)
    if type(plan) is StructuralEnginePlan376:
        return _structural376(inputs, request)
    if zone in ("B2", "S2") and type(plan) is B2S2PreviewPlan371:
        return inspect_b2s2_baseline_preview(
            inputs, zone_id=zone, strategy=strategy, plan=plan)
    if zone == "B5" and type(plan) is B5EnginePlan375:
        return inspect_b5_baseline_confirmation(
            inputs, strategy=strategy, variant_id=variant, retest_plan=plan.retest,
            rf_plan=plan.rf, volume_plan=plan.volume)
    if zone == "S7" and type(plan) is S7EnginePlan375:
        return inspect_s7_baseline_preview(
            inputs, strategy=strategy, variant_id=variant, origin_plan=plan.origin,
            micro_plan=plan.micro)
    raise ValueError("MST_375_PLAN_TYPE_MISMATCH")


def _row375(inputs, decision, request):
    if request is None:
        reason = ("PREVIEW_NOT_CONFIGURED" if decision.zone_id in PREVIEW_ZONES
                  else "FULL_DETECTOR_SPEC_PENDING")
        return BaselineZonePreview375(decision, None, reason, None)
    try:
        preview = _dispatch375(inputs, request)
    except (TypeError, ValueError):
        # Malformed explicit preview configuration is isolated to its scope;
        # never echo exception text or manufacture a negative signal.
        return BaselineZonePreview375(decision, None, "PREVIEW_REJECTED_UNVERIFIED", None)
    if preview.status is not DecisionStatus.UNVERIFIED or preview.action_eligible is not False:
        raise RuntimeError("MST_375_PREVIEW_AUTHORITY_DRIFT")
    return BaselineZonePreview375(decision, request.variant_id,
                                 "PREVIEW_EVALUATED_UNVERIFIED", preview)


def evaluate_baseline_preview(inputs, *, requests=()):
    """Produce all 16 rows independently for each strategy.

    Explicit requests run the existing bound ingredient path, never a full
    approved detector. Unconfigured/unsupported zones remain UNVERIFIED.
    An invalid batch scope is rejected; a malformed per-zone plan is isolated.
    Unexpected runtime errors propagate, never produce a completed report.
    """
    if type(inputs) is not BaselineResolvedInputs:
        raise TypeError("MST_375_BASELINE_INPUT_REQUIRED")
    indexed = _request_index375(requests)
    decisions = tuple(d for strategy in Strategy
                      for d in evaluate_unimplemented_zones(strategy, inputs.as_of_utc))
    rows = tuple(_row375(inputs, d, indexed.get((d.zone_id, d.strategy))) for d in decisions)
    return BaselineEnginePreview375(inputs.as_of_utc, rows)

@dataclass(frozen=True)
class D1ContextPlan383:
    lookback: int
    high_indices: tuple[int, ...]
    low_indices: tuple[int, ...]
    left_count: int
    right_count: int
    tie_policy: TiePolicy


# Source §24.4: explicit CURRENT D1 trend requirements only.
# Historical decline/uptrend, alternate bases and continuation are separate.
_D1_CONTEXT_PHASES383 = (
    ("B2", "R0", "UP"), ("B2", "R_F", "UP"),
    ("B7", "R0", "DOWN"), ("B7", "R_F", "DOWN"),
    ("S2", "R0", "DOWN"), ("S2", "R_F", "DOWN"),
    ("S3", "R0", "UP"),
)


def _current_d1_context383(inputs, plan):
    if type(plan) is not D1ContextPlan383:
        raise TypeError("MST_383_EXPLICIT_D1_CONTEXT_PLAN")
    return inspect_current_d1_context(inputs, **asdict(plan))


def _context_phase_rows383(context):
    relation = context["relation"]
    direction = {"HH_HL_GEOMETRY": "UP", "LH_LL_GEOMETRY": "DOWN"}.get(context["structure"])
    return tuple(_context_phase383(z, p, expected, relation, direction)
                 for z, p, expected in _D1_CONTEXT_PHASES383)


def _context_phase383(zone, phase, expected, relation, direction):
    observation = "CONTEXT_UNRESOLVED"
    if relation == "ALIGNED_GEOMETRY_ONLY":
        observation = "DIRECTION_ALIGNED_ONLY" if direction == expected else "OPPOSITE_DIRECTION_ONLY"
    return {"zone_id": zone, "phase": phase, "expected_direction": expected,
            "observation": observation, "phase_verified": False,
            "historical_trend_preserved": False, "action_eligible": False}


def evaluate_baseline_context_preview(inputs, *, trend_plan, requests=()):
    """Run actual engine and one shared current D1 context on identical input.

    Separate redacted contract: no detached feature, no phase promotion and
    no duplicate evidence count per zone or strategy. R_F continuity is not
    established by a same-cutoff context snapshot.
    """
    result = evaluate_baseline_preview(inputs, requests=requests).safe_phase_summary()
    context = _current_d1_context383(inputs, trend_plan)
    return _attach_context383(result, context)


def _attach_context383(result, context):
    result["schema"] = "mst.private.baseline_engine_context_preview.v0.1"
    result["shared_d1_context"] = context
    result["d1_context_phase_references"] = _context_phase_rows383(context)
    return result

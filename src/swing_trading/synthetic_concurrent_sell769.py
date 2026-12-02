"""§769–778 common synthetic liquidation replay; no trading authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import Lifecycle666
from .synthetic_multisell739 import SellResult746
from .synthetic_portfolio_sales679 import (
    PortfolioLiquidation685, SaleRecord682, CashReceipt684, apply_sale686, settle_cash687,
)
from .synthetic_portfolio669 import _encode678


@dataclass(frozen=True)
class ConcurrentSellPlan769:
    initial: PortfolioLiquidation685
    cutoff: datetime
    results: tuple[SellResult746,...]

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.initial) is not PortfolioLiquidation685:
            raise ValueError("MST_769_EXACT_FROZEN_PORTFOLIO")
        self.initial.__post_init__()
        if self.cutoff < self.initial.as_of:
            raise ValueError("MST_769_CAUSAL_CUTOFF")
        if type(self.results) is not tuple or len(self.results)>256:
            raise ValueError("MST_769_BOUNDED_RESULTS")
        for r in self.results:
            _scope769(self,r)


def _scope769(plan: ConcurrentSellPlan769,result: SellResult746) -> None:
    if type(result) is not SellResult746:
        raise ValueError("MST_769_TYPED_RESULT")
    result.__post_init__()
    schedule = result.inventory.schedule
    if schedule.initial != plan.initial or schedule.cutoff != plan.cutoff:
        raise ValueError("MST_769_EXACT_SHARED_INITIAL_AND_CUTOFF")


def validate_sell_inventory770(plan: ConcurrentSellPlan769) -> None:
    if type(plan) is not ConcurrentSellPlan769:
        raise ValueError("MST_770_EXACT_PLAN")
    plan.__post_init__()
    orders = set(plan.initial.base.order_ids)
    alerts = set(plan.initial.base.alert_ids)
    observations = {l.proof.fill.observation_id for l in plan.initial.base.lots}
    for s in plan.initial.sales:
        orders.add(s.proof.order.order_id)
        alerts.add(s.proof.order.alert_id)
        observations.add(s.proof.fill.observation_id)
    instruments: set[tuple[str,str]] = set()
    for r in plan.results:
        schedule = r.inventory.schedule
        o = schedule.order
        key = o.instrument_id,o.venue
        if o.order_id in orders or o.alert_id in alerts or key in instruments:
            raise ValueError("MST_770_REUSED_ORDER_OR_COMPETING_INSTRUMENT")
        ids = {q.observation_id for e in schedule.sessions for q in e.observations}
        if observations & ids:
            raise ValueError("MST_770_REUSED_GLOBAL_LIQUIDITY")
        orders.add(o.order_id)
        alerts.add(o.alert_id)
        observations.update(ids)
        instruments.add(key)


@dataclass(frozen=True)
class ConcurrentReceipts771:
    plan: ConcurrentSellPlan769
    observed_through: datetime
    receipts: tuple[CashReceipt684,...]

    def __post_init__(self) -> None:
        require_utc(self.observed_through)
        validate_sell_inventory770(self.plan)
        if self.observed_through < self.plan.cutoff:
            raise ValueError("MST_771_CAUSAL_SETTLEMENT_HORIZON")
        if type(self.receipts) is not tuple or len(self.receipts)>4096:
            raise ValueError("MST_771_BOUNDED_RECEIPTS")
        _receipts771(self)


def _receipts771(evidence: ConcurrentReceipts771) -> None:
    expected = {s.proof.fill.observation_id:s for r in evidence.plan.results for s in r.records}
    for r in evidence.receipts:
        if type(r) is not CashReceipt684:
            raise ValueError("MST_771_TYPED_RECEIPT")
        r.terms.__post_init__()
        r.__post_init__()
        sale = r.terms.sale
        if expected.pop(sale.proof.fill.observation_id,None)!=sale:
            raise ValueError("MST_771_UNIQUE_EXACT_NEW_SALE_RECEIPT")
        if r.known_utc>evidence.observed_through:
            raise ValueError("MST_771_FUTURE_RECEIPT")


SellEvent772 = SaleRecord682 | CashReceipt684


def event_key772(event: SellEvent772) -> tuple[datetime,int,str]:
    if type(event) is SaleRecord682:
        return event.proof.cutoff,0,event.proof.fill.observation_id
    if type(event) is CashReceipt684:
        return event.known_utc,1,event.terms.sale.proof.fill.observation_id
    raise ValueError("MST_772_EXACT_SALE_OR_RECEIPT")


def ordered_sell_events772(evidence: ConcurrentReceipts771) -> tuple[SellEvent772,...]:
    if type(evidence) is not ConcurrentReceipts771:
        raise ValueError("MST_772_EXACT_EVIDENCE")
    evidence.__post_init__()
    events: tuple[SellEvent772,...] = tuple(s for r in evidence.plan.results for s in r.records)+evidence.receipts
    if len(events)>8192:
        raise ValueError("MST_772_BOUNDED_EVENT_INVENTORY")
    return tuple(sorted(events,key=event_key772))


def replay_sell773(evidence: ConcurrentReceipts771) -> tuple[PortfolioLiquidation685,...]:
    events = ordered_sell_events772(evidence)
    state = evidence.plan.initial
    states = [state]
    for event in events:
        if isinstance(event,SaleRecord682):
            state = apply_sale686(state,event)
        else:
            state = settle_cash687(state,event)
        if state.as_of>evidence.observed_through:
            raise ValueError("MST_773_EVENT_AFTER_OBSERVATION_HORIZON")
        states.append(state)
    return tuple(states)


@dataclass(frozen=True)
class ConcurrentSellResult774:
    evidence: ConcurrentReceipts771
    states: tuple[PortfolioLiquidation685,...]
    final: PortfolioLiquidation685

    def __post_init__(self) -> None:
        expected = replay_sell773(self.evidence)
        if type(self.states) is not tuple or self.states!=expected:
            raise ValueError("MST_774_EXACT_REPLAY_STATES")
        if type(self.final) is not PortfolioLiquidation685 or self.final!=replace(expected[-1],as_of=self.evidence.observed_through):
            raise ValueError("MST_774_EXACT_FINAL_LIQUIDATION")


def concurrent_sell774(evidence: ConcurrentReceipts771) -> ConcurrentSellResult774:
    states = replay_sell773(evidence)
    return ConcurrentSellResult774(evidence,states,replace(states[-1],as_of=evidence.observed_through))


@dataclass(frozen=True)
class SellOrder775:
    order_id: str
    requested: int
    filled: int
    remaining: int
    lifecycle: Lifecycle666
    proceeds: Fraction
    settled: Fraction
    pending: Fraction


def _sell_order775(result: ConcurrentSellResult774,isolated: SellResult746) -> SellOrder775:
    order = isolated.inventory.schedule.order
    actual = tuple(s for s in result.final.sales if s.proof.order.order_id==order.order_id)
    if actual!=isolated.records:
        raise ValueError("MST_775_EXACT_REPLAYED_SALE_RECORDS")
    proceeds = sum((s.proceeds for s in actual),Fraction(0))
    settled = sum((r.proceeds for r in result.final.receipts
                   if r.terms.sale.proof.order.order_id==order.order_id),Fraction(0))
    state = isolated.order_state
    return SellOrder775(order.order_id,order.shares,state.filled,state.remaining,
                         state.state,proceeds,settled,proceeds-settled)


def sell_orders775(result: ConcurrentSellResult774) -> tuple[SellOrder775,...]:
    if type(result) is not ConcurrentSellResult774:
        raise ValueError("MST_775_EXACT_RESULT")
    result.__post_init__()
    rows = tuple(_sell_order775(result,r) for r in result.evidence.plan.results)
    return tuple(sorted(rows,key=lambda row:row.order_id))


@dataclass(frozen=True)
class SaleCapital776:
    net_proceeds: Fraction
    settled_new_cash: Fraction
    pending_new_cash: Fraction
    risk_released: Fraction
    sold_shares: int
    peak_total_pending_cash: Fraction
    final_available_cash: Fraction


def sale_capital776(result: ConcurrentSellResult774) -> SaleCapital776:
    rows = sell_orders775(result)
    initial,final = result.evidence.plan.initial,result.final
    proceeds = sum((r.proceeds for r in rows),Fraction(0))
    settled = sum((r.settled for r in rows),Fraction(0))
    pending = proceeds-settled
    sold = sum(r.filled for r in rows)
    risk = sum((s.risk_released for r in result.evidence.plan.results for s in r.records),Fraction(0))
    if (final.available_cash-initial.available_cash,final.pending_proceeds-initial.pending_proceeds)!= (settled,pending):
        raise ValueError("MST_776_CASH_CONSERVATION")
    if (initial.total_risk-final.total_risk,initial.held_shares-final.held_shares)!=(risk,sold):
        raise ValueError("MST_776_RISK_SHARE_CONSERVATION")
    return SaleCapital776(proceeds,settled,pending,risk,sold,
                          max(s.pending_proceeds for s in result.states),final.available_cash)


from .synthetic_concurrent759 import ConcurrentResult765, ConcurrentReport768, concurrent_report768
from .synthetic_portfolio_sales679 import initial_liquidation685


@dataclass(frozen=True)
class ConcurrentRoundTrip777:
    buy: ConcurrentResult765
    sell: ConcurrentSellResult774

    def __post_init__(self) -> None:
        if type(self.buy) is not ConcurrentResult765 or type(self.sell) is not ConcurrentSellResult774:
            raise ValueError("MST_777_EXACT_BUY_SELL_RESULTS")
        self.buy.__post_init__()
        self.sell.__post_init__()
        if self.buy.final.reservations:
            raise ValueError("MST_777_ACTIVE_BUY_RESERVATIONS_UNSUPPORTED")
        if self.sell.evidence.plan.initial!=initial_liquidation685(self.buy.final):
            raise ValueError("MST_777_EXACT_COMMON_CAPITAL_CONTINUITY")


from .synthetic_portfolio_metrics699 import MetricScope699, OutcomeQuality703, outcome_quality703, turnover705, Turnover705


@dataclass(frozen=True)
class RoundTripReport778:
    buy: ConcurrentReport768
    sales: tuple[SellOrder775,...]
    capital: SaleCapital776
    outcomes: OutcomeQuality703
    turnover: Turnover705
    remaining_shares: int
    remaining_risk: Fraction
    digest: str
    scope: str = "SYNTHETIC_SHARED_BUDGET_DISTINCT_INSTRUMENT_ROUND_TRIP"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def round_trip_report778(round_trip: ConcurrentRoundTrip777) -> RoundTripReport778:
    if type(round_trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_778_EXACT_ROUND_TRIP")
    round_trip.__post_init__()
    final = round_trip.sell.final
    scope = MetricScope699(final,"concurrent-round-trip",final.as_of)
    encoded = json.dumps(asdict(round_trip),default=_encode678,sort_keys=True,separators=(",",":"))
    return RoundTripReport778(concurrent_report768(round_trip.buy),sell_orders775(round_trip.sell),
                              sale_capital776(round_trip.sell),outcome_quality703(scope),turnover705(scope),
                              final.held_shares,final.total_risk,sha256(encoded.encode("utf-8")).hexdigest())

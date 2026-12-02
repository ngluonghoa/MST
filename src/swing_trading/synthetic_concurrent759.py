"""§759–768 causal concurrent synthetic buy replay; no trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import Lifecycle666, Terminal666
from .synthetic_multisession729 import MultiSessionResult735, buy_proofs736
from .synthetic_portfolio669 import (
    BuyRisk670, BuyProof669, PortfolioConfig671, PortfolioState674,
    initial_portfolio674, reserve_order675, apply_buy676, release_order677, _encode678,
)


@dataclass(frozen=True)
class ConcurrentBuy759:
    risk: BuyRisk670
    result: MultiSessionResult735

    def __post_init__(self) -> None:
        if type(self.risk) is not BuyRisk670 or type(self.result) is not MultiSessionResult735:
            raise ValueError("MST_759_EXACT_RISK_RESULT")
        self.risk.__post_init__()
        self.result.__post_init__()
        if self.risk.order != self.result.schedule.order:
            raise ValueError("MST_759_EXACT_ORDER")
        if any(e.terms != self.risk.terms for e in self.result.schedule.sessions):
            raise ValueError("MST_759_FIXED_TERMS_REPLAY")
        terminal = self.result.terminal
        if terminal is not None and terminal.event_utc != terminal.known_utc:
            raise ValueError("MST_759_DELAYED_TERMINAL_UNSUPPORTED")


@dataclass(frozen=True)
class ConcurrentPlan760:
    config: PortfolioConfig671
    cutoff: datetime
    buys: tuple[ConcurrentBuy759,...]

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_760_EXACT_CONFIG")
        self.config.__post_init__()
        if self.cutoff < self.config.frozen_utc:
            raise ValueError("MST_760_CAUSAL_CUTOFF")
        if type(self.buys) is not tuple or len(self.buys) > 256:
            raise ValueError("MST_760_BOUNDED_BUY_INVENTORY")
        for b in self.buys:
            _scope760(self,b)


def _scope760(plan: ConcurrentPlan760, buy: ConcurrentBuy759) -> None:
    if type(buy) is not ConcurrentBuy759:
        raise ValueError("MST_760_TYPED_BUY")
    buy.__post_init__()
    config,risk = plan.config,buy.risk
    if (risk.order.plan.strategy,risk.currency_policy,risk.unit_multiplier) != (
            config.strategy,config.currency_policy,config.unit_multiplier):
        raise ValueError("MST_760_EXACT_UNITS_STRATEGY")
    if not config.frozen_utc <= risk.order.plan.frozen_utc <= risk.order.submitted_utc:
        raise ValueError("MST_760_CAUSAL_ORDER")
    if buy.result.schedule.cutoff != plan.cutoff:
        raise ValueError("MST_760_COMMON_CUTOFF")


def _overlap761(a: ConcurrentBuy759,b: ConcurrentBuy759) -> bool:
    x,y = a.risk.order,b.risk.order
    return ((x.instrument_id,x.venue)==(y.instrument_id,y.venue)
            and max(x.submitted_utc,y.submitted_utc)<min(x.expires_utc,y.expires_utc))


def validate_inventory761(plan: ConcurrentPlan760) -> None:
    if type(plan) is not ConcurrentPlan760:
        raise ValueError("MST_761_EXACT_PLAN")
    plan.__post_init__()
    orders: set[str] = set()
    alerts: set[str] = set()
    observations: set[str] = set()
    for i,b in enumerate(plan.buys):
        o = b.risk.order
        if o.order_id in orders or o.alert_id in alerts:
            raise ValueError("MST_761_REUSED_ORDER_ALERT")
        if any(_overlap761(b,a) for a in plan.buys[:i]):
            raise ValueError("MST_761_SHARED_INSTRUMENT_MATCHING_UNSUPPORTED")
        orders.add(o.order_id)
        alerts.add(o.alert_id)
        ids = {q.observation_id for e in b.result.schedule.sessions for q in e.observations}
        if observations & ids:
            raise ValueError("MST_761_REUSED_LIQUIDITY_OBSERVATION")
        observations.update(ids)


from .synthetic_timeline719 import Reserve719, Buy720, Release721

ConcurrentEvent762 = Reserve719 | Buy720 | Release721


def order_events762(buy: ConcurrentBuy759) -> tuple[ConcurrentEvent762,...]:
    if type(buy) is not ConcurrentBuy759:
        raise ValueError("MST_762_EXACT_BUY")
    buy.__post_init__()
    result = buy.result
    events: list[ConcurrentEvent762] = [Reserve719(buy.risk)]
    events.extend(Buy720(p) for p in buy_proofs736(result))
    if result.terminal is not None:
        events.append(Release721(buy.risk.order.order_id,result.terminal.known_utc,result.terminal))
    elif result.state.state is Lifecycle666.EXPIRED:
        events.append(Release721(buy.risk.order.order_id,buy.risk.order.expires_utc))
    return tuple(events)


def event_key763(event: ConcurrentEvent762) -> tuple[datetime,int,str]:
    if isinstance(event,Reserve719):
        return event.risk.order.submitted_utc,0,event.risk.order.order_id
    if isinstance(event,Buy720):
        return event.proof.fill.event_utc,1,event.proof.order.order_id
    if isinstance(event,Release721):
        return event.cutoff,2,event.order_id
    raise ValueError("MST_763_EXACT_EVENT")


def ordered_events763(plan: ConcurrentPlan760) -> tuple[ConcurrentEvent762,...]:
    validate_inventory761(plan)
    events = tuple(e for b in plan.buys for e in order_events762(b))
    if len(events)>16384:
        raise ValueError("MST_763_BOUNDED_EVENT_COUNT")
    return tuple(sorted(events,key=event_key763))


def replay_states764(plan: ConcurrentPlan760) -> tuple[PortfolioState674,...]:
    events = ordered_events763(plan)
    state = initial_portfolio674(plan.config)
    states = [state]
    for event in events:
        state = event.apply(state)
        if state.as_of > plan.cutoff:
            raise ValueError("MST_764_EVENT_AFTER_COMMON_CUTOFF")
        states.append(state)
    return tuple(states)


@dataclass(frozen=True)
class ConcurrentResult765:
    plan: ConcurrentPlan760
    states: tuple[PortfolioState674,...]
    final: PortfolioState674

    def __post_init__(self) -> None:
        expected = replay_states764(self.plan)
        if type(self.states) is not tuple or self.states != expected:
            raise ValueError("MST_765_EXACT_REPLAYED_STATES")
        final = replace(expected[-1],as_of=self.plan.cutoff)
        if type(self.final) is not PortfolioState674 or self.final != final:
            raise ValueError("MST_765_EXACT_FINAL_STATE")


def concurrent_result765(plan: ConcurrentPlan760) -> ConcurrentResult765:
    states = replay_states764(plan)
    return ConcurrentResult765(plan,states,replace(states[-1],as_of=plan.cutoff))


@dataclass(frozen=True)
class ConcurrentOrder766:
    order_id: str
    requested_shares: int
    filled_shares: int
    reserved_shares: int
    state: Lifecycle666


def _order766(result: ConcurrentResult765,buy: ConcurrentBuy759) -> ConcurrentOrder766:
    order = buy.risk.order
    actual = tuple(l.proof for l in result.final.lots if l.proof.order.order_id==order.order_id)
    if actual != buy_proofs736(buy.result):
        raise ValueError("MST_766_EXACT_ORDER_FILL_PROOFS")
    remaining = sum(r.remaining for r in result.final.reservations if r.risk.order.order_id==order.order_id)
    state = buy.result.state
    expected = state.remaining if state.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) else 0
    if remaining != expected:
        raise ValueError("MST_766_EXACT_REMAINING_RESERVATION")
    return ConcurrentOrder766(order.order_id,order.shares,state.filled,remaining,state.state)


def reconcile_orders766(result: ConcurrentResult765) -> tuple[ConcurrentOrder766,...]:
    if type(result) is not ConcurrentResult765:
        raise ValueError("MST_766_EXACT_RESULT")
    result.__post_init__()
    return tuple(_order766(result,b) for b in sorted(result.plan.buys,key=lambda b:b.risk.order.order_id))


@dataclass(frozen=True)
class Exposure767:
    max_risk: Fraction
    max_cash_reserved: Fraction
    min_available_cash: Fraction
    max_instruments: int
    peak_capital_committed: Fraction


def _instrument_count767(state: PortfolioState674) -> int:
    orders = tuple(r.risk.order for r in state.reservations)+tuple(l.risk.order for l in state.lots)
    return len({(o.instrument_id,o.venue) for o in orders})


def exposure767(result: ConcurrentResult765) -> Exposure767:
    if type(result) is not ConcurrentResult765:
        raise ValueError("MST_767_EXACT_RESULT")
    result.__post_init__()
    states = result.states
    initial = result.plan.config.initial_cash
    return Exposure767(max(s.total_risk for s in states),max(s.cash_reserved for s in states),
                       min(s.available_cash for s in states),
                       max(_instrument_count767(s) for s in states),
                       max(initial-s.available_cash for s in states))


@dataclass(frozen=True)
class ConcurrentReport768:
    orders: tuple[ConcurrentOrder766,...]
    exposure: Exposure767
    settled_cash: Fraction
    cash_reserved: Fraction
    available_cash: Fraction
    position_risk: Fraction
    digest: str
    scope: str = "SYNTHETIC_SHARED_BUY_BUDGET_DISTINCT_MATCHING_INVENTORIES"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def concurrent_report768(result: ConcurrentResult765) -> ConcurrentReport768:
    orders = reconcile_orders766(result)
    exposure = exposure767(result)
    final = result.final
    encoded = json.dumps(asdict(result),default=_encode678,sort_keys=True,separators=(",",":"))
    return ConcurrentReport768(orders,exposure,final.cash,final.cash_reserved,
                               final.available_cash,final.total_risk,
                               sha256(encoded.encode("utf-8")).hexdigest())

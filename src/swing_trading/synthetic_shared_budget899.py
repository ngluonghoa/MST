"""§899–908 synthetic shared-buy budget evidence; no live account or release authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .synthetic_portfolio669 import PortfolioConfig671, BuyRisk670
from .synthetic_shared_sessions889 import Replay895, lifecycle896
from .synthetic_execution659 import SimulatedFill665, Lifecycle666, fill_cash667
from .synthetic_manifest849 import _digest849
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class Budget899:
    replay: Replay895
    config: PortfolioConfig671
    risks: tuple[BuyRisk670,...]

    def __post_init__(self) -> None:
        if type(self.replay) is not Replay895 or type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_899_EXACT_REPLAY_CONFIG")
        lifecycle896(self.replay)
        self.config.__post_init__()
        self._risks()

    def _risks(self) -> None:
        contenders = self.replay.study.orders.contenders
        if type(self.risks) is not tuple or len(self.risks)!=len(contenders):
            raise ValueError("MST_899_EXACT_RISK_INVENTORY")
        for c,r in zip(contenders,self.risks):
            if type(r) is not BuyRisk670 or r.order!=c.order:
                raise ValueError("MST_899_EXACT_ORDER_RISK")
            r.__post_init__()
            self._scope(r)

    def _scope(self,r: BuyRisk670) -> None:
        c,o = self.config,r.order
        if o.action is not VNAction.BUY or (o.plan.strategy,r.currency_policy,r.unit_multiplier)!=(
                c.strategy,c.currency_policy,c.unit_multiplier):
            raise ValueError("MST_899_EXACT_PORTFOLIO_SCOPE")
        if c.frozen_utc>o.plan.frozen_utc:
            raise ValueError("MST_899_CAUSAL_CONFIG")

def _fills900(budget: Budget899) -> tuple[tuple[SimulatedFill665,BuyRisk670],...]:
    by_id = {r.order.order_id:r for r in budget.risks}
    result = []
    for row,pool in zip(budget.replay.traces,budget.replay.study.orders.calendar.pools):
        for a in row.allocations:
            for f in a.fills:
                r = by_id[f.order_id]
                if r.terms!=pool.evidence.terms or f.price<=r.stop:
                    raise ValueError("MST_900_FIXED_TERMS_AND_STOP")
                result.append((f,r))
    return tuple(result)


def fill_cost900(budget: Budget899) -> tuple[tuple[str,str,Fraction],...]:
    if type(budget) is not Budget899:
        raise ValueError("MST_900_EXACT_BUDGET")
    budget.__post_init__()
    return tuple((f.order_id,f.observation_id,-fill_cash667(f,r.terms,f.known_utc).cash_delta*
                  Fraction(r.unit_multiplier)) for f,r in _fills900(budget))

class Kind901(str,Enum):
    RESERVE = "RESERVE"
    RELEASE = "RELEASE"
    FILL = "FILL"


@dataclass(frozen=True)
class Event901:
    at: datetime
    kind: Kind901
    order_id: str
    shares: int
    cost: Fraction = Fraction(0)
    observation_id: str = ""


def events901(budget: Budget899) -> tuple[Event901,...]:
    costs = {(o,q):v for o,q,v in fill_cost900(budget)}
    rows = lifecycle896(budget.replay)
    terminal = {t.order_id:t.event_utc for t in budget.replay.study.terminals}
    result = []
    for r,row in zip(budget.risks,rows):
        o = r.order
        result.append(Event901(o.submitted_utc,Kind901.RESERVE,o.order_id,o.shares))
        for f in row.fills:
            result.append(Event901(f.known_utc,Kind901.FILL,o.order_id,f.shares,
                                   costs[(o.order_id,f.observation_id)],f.observation_id))
        if row.state.state in (Lifecycle666.CANCELLED,Lifecycle666.REJECTED,Lifecycle666.EXPIRED):
            result.append(Event901(terminal.get(o.order_id,o.expires_utc),Kind901.RELEASE,
                                   o.order_id,row.state.remaining))
    rank = {Kind901.RESERVE:0,Kind901.RELEASE:1,Kind901.FILL:2}
    order = {r.order.order_id:i for i,r in enumerate(budget.risks)}
    return tuple(sorted(result,key=lambda e:(e.at,rank[e.kind],order[e.order_id],e.observation_id)))

@dataclass(frozen=True)
class Balance902:
    order_id: str
    reserved_shares: int
    acquired_shares: int
    spent: Fraction


@dataclass(frozen=True)
class State902:
    at: datetime
    balances: tuple[Balance902,...]

    def cash(self,config: PortfolioConfig671) -> Fraction:
        return config.initial_cash-sum((b.spent for b in self.balances),Fraction(0))

    def reserved(self,risks: tuple[BuyRisk670,...]) -> Fraction:
        return sum((r.cash_per_share*b.reserved_shares for b,r in zip(self.balances,risks)),Fraction(0))

    def risk(self,risks: tuple[BuyRisk670,...]) -> Fraction:
        return sum((r.risk_per_share*(b.reserved_shares+b.acquired_shares)
                    for b,r in zip(self.balances,risks)),Fraction(0))


def initial902(budget: Budget899) -> State902:
    if type(budget) is not Budget899:
        raise ValueError("MST_902_EXACT_BUDGET")
    budget.__post_init__()
    return State902(budget.config.frozen_utc,tuple(Balance902(r.order.order_id,0,0,Fraction(0))
                                                 for r in budget.risks))

def _limits903(budget: Budget899,state: State902) -> None:
    if state.cash(budget.config)<state.reserved(budget.risks):
        raise ValueError("MST_903_CASH_LIMIT")
    if state.risk(budget.risks)>budget.config.risk_limit:
        raise ValueError("MST_903_RISK_LIMIT")


def _reserve903(balance: Balance902,risk: BuyRisk670,event: Event901) -> Balance902:
    if event.at!=risk.order.submitted_utc or event.shares!=risk.order.shares:
        raise ValueError("MST_903_EXACT_RESERVATION")
    if balance.reserved_shares or balance.acquired_shares or balance.spent:
        raise ValueError("MST_903_RESERVATION_REUSE")
    return Balance902(balance.order_id,event.shares,0,Fraction(0))


def reserve_prefix903(budget: Budget899) -> State902:
    events = events901(budget)
    state = initial902(budget)
    for event in events:
        if event.kind is not Kind901.RESERVE:
            break
        rows = tuple(_reserve903(b,r,event) if b.order_id==event.order_id else b
                     for b,r in zip(state.balances,budget.risks))
        state = State902(event.at,rows)
        _limits903(budget,state)
    return state

def _fill904(balance: Balance902,risk: BuyRisk670,event: Event901) -> Balance902:
    if not 0<event.shares<=balance.reserved_shares or event.shares%risk.terms.lot:
        raise ValueError("MST_904_RESERVED_LOTS")
    if not 0<event.cost<=risk.cash_per_share*event.shares:
        raise ValueError("MST_904_RESERVED_COST")
    return Balance902(balance.order_id,balance.reserved_shares-event.shares,
                      balance.acquired_shares+event.shares,balance.spent+event.cost)


def _event_balance904(balance: Balance902,risk: BuyRisk670,event: Event901) -> Balance902:
    if event.kind is Kind901.RESERVE:
        return _reserve903(balance,risk,event)
    if event.kind is Kind901.FILL:
        return _fill904(balance,risk,event)
    raise ValueError("MST_904_RELEASE_NOT_APPLIED")


def _prefix904(budget: Budget899) -> State902:
    state = initial902(budget)
    for event in events901(budget):
        if event.kind is Kind901.RELEASE:
            break
        rows = tuple(_event_balance904(b,r,event) if b.order_id==event.order_id else b
                     for b,r in zip(state.balances,budget.risks))
        state = State902(event.at,rows)
        _limits903(budget,state)
    return state

def _release905(balance: Balance902,event: Event901) -> Balance902:
    if not 0<event.shares==balance.reserved_shares or event.cost!=0:
        raise ValueError("MST_905_EXACT_UNFILLED_RELEASE")
    return Balance902(balance.order_id,0,balance.acquired_shares,balance.spent)


def _step905(budget: Budget899,state: State902,event: Event901) -> State902:
    if event.at<state.at:
        raise ValueError("MST_905_CAUSAL_EVENT")
    rows = []
    for b,r in zip(state.balances,budget.risks):
        if b.order_id!=event.order_id:
            rows.append(b)
        elif event.kind is Kind901.RELEASE:
            rows.append(_release905(b,event))
        else:
            rows.append(_event_balance904(b,r,event))
    new = State902(event.at,tuple(rows))
    _limits903(budget,new)
    return new

def states906(budget: Budget899) -> tuple[State902,...]:
    events = events901(budget)
    if len(events)>8192:
        raise ValueError("MST_906_BOUNDED_EVENTS")
    state = initial902(budget)
    states = [state]
    for event in events:
        state = _step905(budget,state,event)
        states.append(state)
    return tuple(states)


@dataclass(frozen=True)
class BudgetTrace906:
    budget: Budget899
    states: tuple[State902,...]

    def __post_init__(self) -> None:
        if type(self.budget) is not Budget899:
            raise ValueError("MST_906_EXACT_BUDGET")
        if type(self.states) is not tuple or self.states!=states906(self.budget):
            raise ValueError("MST_906_EXACT_STATES")


def trace906(budget: Budget899) -> BudgetTrace906:
    return BudgetTrace906(budget,states906(budget))

@dataclass(frozen=True)
class BudgetMetrics907:
    cash: Fraction
    reserved: Fraction
    available: Fraction
    risk: Fraction
    peak_risk: Fraction
    peak_reserved: Fraction
    acquired: int


def _reconcile907(trace: BudgetTrace906) -> None:
    b = trace.budget
    rows = lifecycle896(b.replay)
    costs: dict[str,Fraction] = {}
    for order,_,cost in fill_cost900(b):
        costs[order] = costs.get(order,Fraction(0))+cost
    for balance,row in zip(trace.states[-1].balances,rows):
        remaining = row.state.remaining if row.state.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) else 0
        expected = (row.order_id,remaining,row.state.filled,costs.get(row.order_id,Fraction(0)))
        if (balance.order_id,balance.reserved_shares,balance.acquired_shares,balance.spent)!=expected:
            raise ValueError("MST_907_FINAL_LIFECYCLE_CONSERVATION")


def metrics907(trace: BudgetTrace906) -> BudgetMetrics907:
    if type(trace) is not BudgetTrace906:
        raise ValueError("MST_907_EXACT_TRACE")
    trace.__post_init__()
    _reconcile907(trace)
    b,s = trace.budget,trace.states[-1]
    cash,reserved = s.cash(b.config),s.reserved(b.risks)
    return BudgetMetrics907(cash,reserved,cash-reserved,s.risk(b.risks),
        max(x.risk(b.risks) for x in trace.states),max(x.reserved(b.risks) for x in trace.states),
        sum(x.acquired_shares for x in s.balances))

@dataclass(frozen=True)
class BudgetReport908:
    digest: str
    metrics: BudgetMetrics907

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def settlement_verified(self) -> bool:
        return False

    @property
    def real_account_verified(self) -> bool:
        return False


def report908(trace: BudgetTrace906) -> BudgetReport908:
    m = metrics907(trace)
    return BudgetReport908(_digest849(asdict(trace)),m)

"""§909–918 shared synthetic liquidation reconciliation; no real settlement or trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_shared_budget899 import BudgetTrace906, metrics907, fill_cost900
from .synthetic_shared_sessions889 import Replay895, lifecycle896
from .synthetic_execution659 import SimulatedFill665, fill_cash667
from .synthetic_manifest849 import _digest849
from .vn_backtest_execution_fixture import VNAction


LotKey909 = tuple[str,str]


@dataclass(frozen=True)
class Lot909:
    acquisition: SimulatedFill665
    cost: Fraction

    @property
    def key(self) -> LotKey909:
        return self.acquisition.order_id,self.acquisition.observation_id


def lots909(trace: BudgetTrace906) -> tuple[Lot909,...]:
    metrics907(trace)
    b = trace.budget
    costs = {(o,q):cost for o,q,cost in fill_cost900(b)}
    lots = tuple(Lot909(f,costs[(f.order_id,f.observation_id)])
                 for row in lifecycle896(b.replay) for f in row.fills)
    if len({x.key for x in lots})!=len(lots):
        raise ValueError("MST_909_DUPLICATE_ACQUISITION")
    return tuple(sorted(lots,key=lambda x:(x.acquisition.known_utc,x.key)))

@dataclass(frozen=True)
class Release910:
    key: LotKey909
    session_index: int
    known_at: datetime
    revision: str

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if type(self.key) is not tuple or len(self.key)!=2 or any(type(x) is not str or not x for x in self.key):
            raise ValueError("MST_910_EXACT_LOT_KEY")
        if type(self.session_index) is not int or self.session_index<0:
            raise ValueError("MST_910_EXACT_RELEASE_SESSION")
        if type(self.revision) is not str or not self.revision.strip():
            raise ValueError("MST_910_EXPLICIT_REVISION")


def _release910(release: Release910,lot: Lot909,cutoff: datetime) -> None:
    if type(release) is not Release910 or release.key!=lot.key:
        raise ValueError("MST_910_EXACT_RELEASE_LOT")
    release.__post_init__()
    f = lot.acquisition
    if release.session_index<f.session_index or not f.known_utc<=release.known_at<=cutoff:
        raise ValueError("MST_910_CAUSAL_RELEASE")


def visible910(release: Release910,lot: Lot909,session_index: int,at: datetime) -> bool:
    require_utc(at)
    _release910(release,lot,max(at,release.known_at))
    return release.known_at<=at and release.session_index<=session_index

@dataclass(frozen=True)
class SaleStudy911:
    buys: BudgetTrace906
    sells: Replay895
    releases: tuple[Release910,...]

    def __post_init__(self) -> None:
        if type(self.buys) is not BudgetTrace906 or type(self.sells) is not Replay895:
            raise ValueError("MST_911_EXACT_REPLAYS")
        metrics = metrics907(self.buys)
        lifecycle896(self.sells)
        if metrics.reserved:
            raise ValueError("MST_911_BUY_RESERVATIONS_OPEN")
        self._scope()
        self._releases()

    def _scope(self) -> None:
        b = self.buys.budget.replay.study.orders.calendar
        s = self.sells.study.orders.calendar
        x,y = b.pools[-1],s.pools[0]
        if y.side is not VNAction.EXIT_LONG_SELL or x.side is not VNAction.BUY:
            raise ValueError("MST_911_EXPLICIT_BUY_SELL")
        if (x.instrument,x.strategy,x.evidence.session.venue)!=(y.instrument,y.strategy,y.evidence.session.venue):
            raise ValueError("MST_911_EXACT_HOLDING_SCOPE")
        if y.evidence.session.opened_utc<b.cutoff or y.evidence.session.session_index<=x.evidence.session.session_index:
            raise ValueError("MST_911_DISJOINT_LIQUIDATION")
        if any(c.order.submitted_utc<b.cutoff for c in self.sells.study.orders.contenders):
            raise ValueError("MST_911_CAUSAL_SELL_SUBMISSION")

    def _releases(self) -> None:
        lots = {l.key:l for l in lots909(self.buys)}
        if type(self.releases) is not tuple or len(self.releases)>len(lots):
            raise ValueError("MST_911_BOUNDED_RELEASES")
        keys = []
        for r in self.releases:
            if type(r) is not Release910 or r.key not in lots:
                raise ValueError("MST_911_FOREIGN_RELEASE")
            _release910(r,lots[r.key],self.sells.study.orders.calendar.cutoff)
            keys.append(r.key)
        if keys!=sorted(set(keys)):
            raise ValueError("MST_911_CANONICAL_RELEASES")

def validate_ids912(study: SaleStudy911) -> None:
    if type(study) is not SaleStudy911:
        raise ValueError("MST_912_EXACT_STUDY")
    study.__post_init__()
    b,s = study.buys.budget.replay.study.orders,study.sells.study.orders
    for field in ("order_id","alert_id"):
        before = {getattr(c.order,field) for c in b.contenders}
        after = {getattr(c.order,field) for c in s.contenders}
        if before & after:
            raise ValueError("MST_912_REUSED_ORDER_ALERT")
    before_quotes = {q.observation_id for p in b.calendar.pools for q in p.evidence.observations}
    after_quotes = {q.observation_id for p in s.calendar.pools for q in p.evidence.observations}
    if before_quotes & after_quotes:
        raise ValueError("MST_912_REUSED_QUOTE")

def _available913(lots: tuple[Lot909,...],releases: dict[LotKey909,Release910],
                  fill: SimulatedFill665,consumed: dict[LotKey909,int]) -> tuple[tuple[Lot909,int],...]:
    result = []
    for lot in lots:
        used = consumed.get(lot.key,0)
        if not 0<=used<=lot.acquisition.shares:
            raise ValueError("MST_913_NO_OVERSELL")
        r = releases.get(lot.key)
        if r is not None and visible910(r,lot,fill.session_index,fill.known_utc):
            result.append((lot,lot.acquisition.shares-used))
    return tuple(result)


def capacities913(study: SaleStudy911) -> tuple[tuple[str,str,int],...]:
    validate_ids912(study)
    fills = tuple(f for t in study.sells.traces for a in t.allocations for f in a.fills)
    lots = lots909(study.buys)
    releases = {r.key:r for r in study.releases}
    if len(lots)*len(fills)>65536:
        raise ValueError("MST_913_BOUNDED_WORK")
    return tuple((f.order_id,f.observation_id,sum(n for _,n in _available913(lots,releases,f,{}))) for f in fills)

@dataclass(frozen=True)
class Allocation914:
    key: LotKey909
    shares: int
    cost: Fraction


@dataclass(frozen=True)
class Sale914:
    fill: SimulatedFill665
    allocations: tuple[Allocation914,...]
    proceeds: Fraction

    @property
    def cost(self) -> Fraction:
        return sum((a.cost for a in self.allocations),Fraction(0))


def _allocate914(fill: SimulatedFill665,available: tuple[tuple[Lot909,int],...],
                 consumed: dict[LotKey909,int]) -> tuple[Allocation914,...]:
    remaining = fill.shares
    rows = []
    for lot,capacity in available:
        n = min(remaining,capacity)
        if n:
            rows.append(Allocation914(lot.key,n,lot.cost*Fraction(n,lot.acquisition.shares)))
            consumed[lot.key] = consumed.get(lot.key,0)+n
            remaining -= n
        if not remaining:
            break
    if remaining:
        raise ValueError("MST_914_INSUFFICIENT_SETTLED_SHARES")
    return tuple(rows)


def sales914(study: SaleStudy911) -> tuple[Sale914,...]:
    validate_ids912(study)
    consumed: dict[LotKey909,int] = {}
    lots = lots909(study.buys)
    releases = {r.key:r for r in study.releases}
    count = sum(len(a.fills) for t in study.sells.traces for a in t.allocations)
    if len(lots)*count>65536:
        raise ValueError("MST_914_BOUNDED_WORK")
    rows = []
    multiplier = Fraction(study.buys.budget.config.unit_multiplier)
    for trace,pool in zip(study.sells.traces,study.sells.study.orders.calendar.pools):
        for a in trace.allocations:
            for f in a.fills:
                allocation = _allocate914(f,_available913(lots,releases,f,consumed),consumed)
                proceeds = fill_cash667(f,pool.evidence.terms,f.known_utc).cash_delta*multiplier
                if proceeds<0:
                    raise ValueError("MST_914_NONNEGATIVE_PROCEEDS")
                rows.append(Sale914(f,allocation,proceeds))
    return tuple(rows)

@dataclass(frozen=True)
class Liquidation915:
    study: SaleStudy911
    sales: tuple[Sale914,...]

    def __post_init__(self) -> None:
        if type(self.study) is not SaleStudy911:
            raise ValueError("MST_915_EXACT_STUDY")
        if type(self.sales) is not tuple or self.sales!=sales914(self.study):
            raise ValueError("MST_915_EXACT_FIFO_TRACE")
        keys = tuple((s.fill.order_id,s.fill.observation_id) for s in self.sales)
        if len(keys)!=len(set(keys)):
            raise ValueError("MST_915_DUPLICATE_SALE")


def liquidation915(study: SaleStudy911) -> Liquidation915:
    return Liquidation915(study,sales914(study))

@dataclass(frozen=True)
class Residual916:
    key: LotKey909
    acquired: int
    sold: int
    remaining: int
    original_cost: Fraction
    realized_cost: Fraction
    residual_cost: Fraction


def residual916(liquidation: Liquidation915) -> tuple[Residual916,...]:
    if type(liquidation) is not Liquidation915:
        raise ValueError("MST_916_EXACT_LIQUIDATION")
    liquidation.__post_init__()
    counts: dict[LotKey909,int] = {}
    costs: dict[LotKey909,Fraction] = {}
    for sale in liquidation.sales:
        for a in sale.allocations:
            counts[a.key] = counts.get(a.key,0)+a.shares
            costs[a.key] = costs.get(a.key,Fraction(0))+a.cost
    rows = []
    for lot in lots909(liquidation.study.buys):
        n,c = counts.get(lot.key,0),costs.get(lot.key,Fraction(0))
        shares = lot.acquisition.shares
        if not 0<=n<=shares or c!=lot.cost*Fraction(n,shares):
            raise ValueError("MST_916_COST_QUANTITY_CONSERVATION")
        rows.append(Residual916(lot.key,shares,n,shares-n,lot.cost,c,lot.cost-c))
    return tuple(rows)

@dataclass(frozen=True)
class Receipt917:
    key: LotKey909
    revision: str
    release_session: int
    known_at: datetime
    received_session: int
    received_at: datetime
    proceeds: Fraction

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        require_utc(self.received_at)
        if type(self.key) is not tuple or len(self.key)!=2 or any(type(k) is not str or not k for k in self.key):
            raise ValueError("MST_917_EXACT_SALE_KEY")
        if type(self.revision) is not str or not self.revision.strip():
            raise ValueError("MST_917_EXACT_RELEASE_REVISION")
        if type(self.release_session) is not int or type(self.received_session) is not int:
            raise ValueError("MST_917_EXACT_SESSIONS")
        if not 0<=self.release_session<=self.received_session or self.known_at>self.received_at:
            raise ValueError("MST_917_CAUSAL_CASH_RELEASE")
        if type(self.proceeds) is not Fraction or self.proceeds<0:
            raise ValueError("MST_917_EXACT_PROCEEDS")


def _receipt917(receipt: Receipt917,sale: Sale914,cutoff: datetime) -> None:
    if type(receipt) is not Receipt917:
        raise ValueError("MST_917_EXACT_RECEIPT")
    receipt.__post_init__()
    f = sale.fill
    if receipt.key!=(f.order_id,f.observation_id) or receipt.proceeds!=sale.proceeds:
        raise ValueError("MST_917_EXACT_SALE_PROCEEDS")
    if receipt.release_session<f.session_index or not f.known_utc<=receipt.known_at<=receipt.received_at<=cutoff:
        raise ValueError("MST_917_CAUSAL_SALE_RECEIPT")


@dataclass(frozen=True)
class Cash917:
    liquidation: Liquidation915
    receipts: tuple[Receipt917,...]
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.liquidation) is not Liquidation915:
            raise ValueError("MST_917_EXACT_LIQUIDATION")
        self.liquidation.__post_init__()
        if self.cutoff<self.liquidation.study.sells.study.orders.calendar.cutoff:
            raise ValueError("MST_917_FINAL_SALE_CUTOFF")
        self._receipts()

    def _receipts(self) -> None:
        sales = {(s.fill.order_id,s.fill.observation_id):s for s in self.liquidation.sales}
        if type(self.receipts) is not tuple or len(self.receipts)>len(sales):
            raise ValueError("MST_917_BOUNDED_RECEIPTS")
        keys = []
        for r in self.receipts:
            if type(r) is not Receipt917 or r.key not in sales:
                raise ValueError("MST_917_FOREIGN_RECEIPT")
            _receipt917(r,sales[r.key],self.cutoff)
            keys.append(r.key)
        if keys!=sorted(set(keys)):
            raise ValueError("MST_917_CANONICAL_RECEIPTS")

@dataclass(frozen=True)
class Report918:
    digest: str
    remaining_shares: int
    residual_cost: Fraction
    realized_pnl: Fraction
    received_cash: Fraction
    receivable: Fraction
    cash: Fraction

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def real_settlement_verified(self) -> bool:
        return False


def report918(cash: Cash917) -> Report918:
    if type(cash) is not Cash917:
        raise ValueError("MST_918_EXACT_CASH")
    cash.__post_init__()
    rows = residual916(cash.liquidation)
    proceeds = sum((s.proceeds for s in cash.liquidation.sales),Fraction(0))
    realized = sum((r.realized_cost for r in rows),Fraction(0))
    received = sum((r.proceeds for r in cash.receipts),Fraction(0))
    base = metrics907(cash.liquidation.study.buys)
    return Report918(_digest849(asdict(cash)),sum(r.remaining for r in rows),
        sum((r.residual_cost for r in rows),Fraction(0)),proceeds-realized,
        received,proceeds-received,base.cash+received)

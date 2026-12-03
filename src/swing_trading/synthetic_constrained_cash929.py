"""Synthetic constrained-sale settlement and causal cost accounting; no trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_settled919 import Replay925, report928
from .synthetic_shared_sale909 import LotKey909, Sale914, Receipt917, Residual916, _receipt917, lots909
from .synthetic_shared_budget899 import metrics907
from .synthetic_manifest849 import _digest849


def sales929(replay: Replay925) -> tuple[Sale914,...]:
    if type(replay) is not Replay925:
        raise ValueError("MST_929_EXACT_REPLAY")
    replay.__post_init__()
    rows = tuple(s for q in replay.quotes for s in q.sales)
    keys = tuple((s.fill.order_id,s.fill.observation_id) for s in rows)
    if len(keys)!=len(set(keys)):
        raise ValueError("MST_929_DUPLICATE_SALE")
    return rows


@dataclass(frozen=True)
class CashEvidence930:
    replay: Replay925
    receipts: tuple[Receipt917,...]
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        sales = {(s.fill.order_id,s.fill.observation_id):s for s in sales929(self.replay)}
        if self.cutoff<self.replay.plan.sells.orders.calendar.cutoff:
            raise ValueError("MST_930_FINAL_SALE_CUTOFF")
        if type(self.receipts) is not tuple or len(self.receipts)>len(sales):
            raise ValueError("MST_930_BOUNDED_RECEIPTS")
        keys = []
        for r in self.receipts:
            if type(r) is not Receipt917 or r.key not in sales:
                raise ValueError("MST_930_FOREIGN_RECEIPT")
            _receipt917(r,sales[r.key],self.cutoff)
            keys.append(r.key)
        if keys!=sorted(set(keys)):
            raise ValueError("MST_930_CANONICAL_RECEIPTS")


@dataclass(frozen=True)
class Event931:
    at: datetime
    kind: int
    key: LotKey909
    proceeds: Fraction


def events931(evidence: CashEvidence930) -> tuple[Event931,...]:
    if type(evidence) is not CashEvidence930:
        raise ValueError("MST_931_EXACT_EVIDENCE")
    evidence.__post_init__()
    sales = (Event931(s.fill.known_utc,0,(s.fill.order_id,s.fill.observation_id),s.proceeds)
             for q in evidence.replay.quotes for s in q.sales)
    receipts = (Event931(r.received_at,1,r.key,r.proceeds) for r in evidence.receipts)
    return tuple(sorted((*sales,*receipts),key=lambda e:(e.at,e.kind,e.key)))


@dataclass(frozen=True)
class CashPoint932:
    event: Event931
    cash: Fraction
    receivable: Fraction


def trace932(evidence: CashEvidence930) -> tuple[CashPoint932,...]:
    events = events931(evidence)
    cash = metrics907(evidence.replay.plan.buys).cash
    pending: dict[LotKey909,Fraction] = {}
    receivable = Fraction(0)
    rows = []
    for e in events:
        if e.kind==0:
            pending[e.key] = e.proceeds
            receivable += e.proceeds
        else:
            if pending.pop(e.key,None)!=e.proceeds:
                raise ValueError("MST_932_RECEIPT_WITHOUT_SALE")
            cash += e.proceeds
            receivable -= e.proceeds
        rows.append(CashPoint932(e,cash,receivable))
    return tuple(rows)


def _asof933(evidence: CashEvidence930,at: datetime) -> None:
    require_utc(at)
    start = evidence.replay.plan.buys.budget.replay.study.orders.calendar.cutoff
    if not start<=at<=evidence.cutoff:
        raise ValueError("MST_933_OUTSIDE_EVIDENCE_WINDOW")


def cash933(evidence: CashEvidence930,at: datetime) -> tuple[Fraction,Fraction]:
    rows = trace932(evidence)
    _asof933(evidence,at)
    visible = tuple(r for r in rows if r.event.at<=at)
    if visible:
        return visible[-1].cash,visible[-1].receivable
    return metrics907(evidence.replay.plan.buys).cash,Fraction(0)


def residual934(evidence: CashEvidence930,at: datetime) -> tuple[Residual916,...]:
    events931(evidence)
    _asof933(evidence,at)
    quantities: dict[LotKey909,int] = {}
    costs: dict[LotKey909,Fraction] = {}
    for s in sales929(evidence.replay):
        if s.fill.known_utc>at:
            continue
        for a in s.allocations:
            quantities[a.key] = quantities.get(a.key,0)+a.shares
            costs[a.key] = costs.get(a.key,Fraction(0))+a.cost
    rows = []
    for lot in lots909(evidence.replay.plan.buys):
        n,c = quantities.get(lot.key,0),costs.get(lot.key,Fraction(0))
        shares = lot.acquisition.shares
        if not 0<=n<=shares or c!=lot.cost*Fraction(n,shares):
            raise ValueError("MST_934_LOT_CONSERVATION")
        rows.append(Residual916(lot.key,shares,n,shares-n,lot.cost,c,lot.cost-c))
    return tuple(rows)


@dataclass(frozen=True)
class CostEquity935:
    cash: Fraction
    receivable: Fraction
    remaining_shares: int
    residual_cost: Fraction
    realized_pnl: Fraction
    cost_equity: Fraction


def equity935(evidence: CashEvidence930,at: datetime) -> CostEquity935:
    cash,receivable = cash933(evidence,at)
    residual = residual934(evidence,at)
    basis = sum((r.residual_cost for r in residual),Fraction(0))
    sold = sum((r.realized_cost for r in residual),Fraction(0))
    proceeds = sum((s.proceeds for s in sales929(evidence.replay) if s.fill.known_utc<=at),Fraction(0))
    pnl = proceeds-sold
    equity = cash+receivable+basis
    if equity!=evidence.replay.plan.buys.budget.config.initial_cash+pnl:
        raise ValueError("MST_935_COST_EQUITY_CONSERVATION")
    return CostEquity935(cash,receivable,sum(r.remaining for r in residual),basis,pnl,equity)


@dataclass(frozen=True)
class SaleStatus936:
    key: LotKey909
    state: str
    proceeds: Fraction


def _state936(receipt: Receipt917|None,at: datetime) -> str:
    if receipt is None or receipt.known_at>at:
        return "UNRELEASED_OR_UNEVIDENCED"
    if receipt.received_at>at:
        return "RELEASE_EVIDENCED_PENDING"
    return "RECEIVED"


def status936(evidence: CashEvidence930,at: datetime) -> tuple[SaleStatus936,...]:
    events931(evidence)
    _asof933(evidence,at)
    receipts = {r.key:r for r in evidence.receipts}
    rows = []
    for s in sales929(evidence.replay):
        if s.fill.known_utc<=at:
            key = (s.fill.order_id,s.fill.observation_id)
            rows.append(SaleStatus936(key,_state936(receipts.get(key),at),s.proceeds))
    return tuple(rows)


def reconcile937(evidence: CashEvidence930) -> CostEquity935:
    final = equity935(evidence,evidence.cutoff)
    report = report928(evidence.replay)
    received = sum((r.proceeds for r in evidence.receipts),Fraction(0))
    expected = (report.remaining_holdings,report.residual_cost,report.realized_pnl,
                report.usable_cash+received,report.unsettled_proceeds-received)
    actual = (final.remaining_shares,final.residual_cost,final.realized_pnl,final.cash,final.receivable)
    if actual!=expected:
        raise ValueError("MST_937_FINAL_RECONCILIATION")
    return final


@dataclass(frozen=True)
class Report938:
    digest: str
    cutoff: datetime
    equity: CostEquity935
    sales: tuple[SaleStatus936,...]

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def real_settlement_verified(self) -> bool:
        return False


def report938(evidence: CashEvidence930) -> Report938:
    final = reconcile937(evidence)
    return Report938(_digest849(asdict(evidence)),evidence.cutoff,final,status936(evidence,evidence.cutoff))

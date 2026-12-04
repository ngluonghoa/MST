"""Synthetic matched execution archive details; no real-market or trade authority."""
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
import json

from .synthetic_benchmark_bundle1099 import Review1107
from .synthetic_benchmark_cost1079 import FillCost1079
from .vn_backtest_execution_fixture import VNAction

Key1119 = tuple[str,int,str,str]


def _scope1119(arm: str, cycle: int) -> None:
    if arm not in ("primary","reference") or type(cycle) is not int or cycle < 0:
        raise ValueError("MST_1119_ARM_CYCLE")


@dataclass(frozen=True)
class FillRecord1119:
    arm: str
    cycle: int
    cost: FillCost1079

    def __post_init__(self) -> None:
        _scope1119(self.arm,self.cycle)
        if type(self.cost) is not FillCost1079:
            raise ValueError("MST_1119_TYPED_COST")
        c = self.cost
        if any(type(v) is not Fraction or v < 0 for v in (c.gross,c.commission,c.tax,c.slippage)):
            raise ValueError("MST_1119_EXACT_COSTS")
        if c.fill.action is VNAction.BUY:
            expected = -c.gross-c.commission-c.tax-c.slippage
        elif c.fill.action is VNAction.EXIT_LONG_SELL:
            expected = c.gross-c.commission-c.tax-c.slippage
        else:
            raise ValueError("MST_1119_LONG_ONLY")
        if type(c.cash_delta) is not Fraction or c.cash_delta != expected:
            raise ValueError("MST_1119_EXACT_CASH")

    @property
    def key(self) -> Key1119:
        return self.arm,self.cycle,self.cost.fill.order_id,self.cost.fill.observation_id


def fills1119(review: Review1107) -> tuple[FillRecord1119,...]:
    if type(review) is not Review1107 or review.decision != "NO_TRADE" or review.historical_performance_verified is not False:
        raise ValueError("MST_1119_SYNTHETIC_REVIEW")
    paired = review.views.costs.paired
    rows = tuple(FillRecord1119(arm,i,row) for arm,chain in
                 (("primary",paired.primary),("reference",paired.reference))
                 for i,cycle in enumerate(chain.cycles) for row in cycle.rows)
    if len({r.key for r in rows}) != len(rows):
        raise ValueError("MST_1119_UNIQUE_FILL")
    return tuple(sorted(rows,key=lambda r:r.key))

from .synthetic_chain_benchmark1049 import Study1050
from .synthetic_constrained_metrics939 import AllocationOutcome939
from .synthetic_multi_metrics1009 import outcomes1009


@dataclass(frozen=True)
class AllocationRecord1120:
    arm: str
    cycle: int
    instrument: str
    venue: str
    allocation: AllocationOutcome939


def allocations1120(study: Study1050, fills: tuple[FillRecord1119,...]) -> tuple[AllocationRecord1120,...]:
    rows = tuple(AllocationRecord1120(arm,i,b.instrument,b.venue,a)
                 for arm,chain in (("primary",study.primary),("reference",study.reference))
                 for i,cycle in enumerate(chain.cycles) for b in outcomes1009(cycle.plan)
                 for a in b.allocations)
    _allocation_cash1120(rows,fills)
    return rows


def _allocation_cash1120(rows: tuple[AllocationRecord1120,...], fills: tuple[FillRecord1119,...]) -> None:
    by_key = {r.key:r for r in fills}
    totals: dict[Key1119,tuple[int,Fraction]] = {}
    for r in rows:
        a = r.allocation
        for pair,side,cash in ((a.lot_key,VNAction.BUY,a.cost),(a.sale_key,VNAction.EXIT_LONG_SELL,a.proceeds)):
            key = (r.arm,r.cycle,*pair)
            f = by_key.get(key)
            if f is None or f.cost.fill.action is not side or (f.cost.fill.instrument_id,f.cost.fill.venue)!=(r.instrument,r.venue):
                raise ValueError("MST_1120_EXACT_ALLOCATION_FILL")
            shares,amount = totals.get(key,(0,Fraction(0)))
            totals[key] = shares+a.shares,amount+cash
    for key,f in by_key.items():
        expected = (f.cost.fill.shares,-f.cost.cash_delta if f.cost.fill.action is VNAction.BUY else f.cost.cash_delta)
        if totals.get(key)!=expected:
            raise ValueError("MST_1120_EXACT_LOT_CASH_AND_SHARES")

"""§679–688 synthetic liquidation of a frozen buy-side portfolio; no real trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import (
    OrderIntent660, VenueTerms661, SessionWindow662, Liquidity663,
    SimulatedFill665, SettlementLot668, simulate_settled_sell668, fill_cash667,
    _identifier,
)
from .synthetic_portfolio669 import PositionLot673, PortfolioState674, _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class ShareRelease679:
    lot: PositionLot673
    revision: str
    release_session: int
    known_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.known_utc)
        if type(self.lot) is not PositionLot673 or not _identifier(self.revision):
            raise ValueError("MST_679_EXACT_LOT_RELEASE")
        if type(self.release_session) is not int or self.release_session < self.lot.proof.fill.session_index:
            raise ValueError("MST_679_EXPLICIT_RELEASE_SESSION")
        if self.known_utc < self.lot.proof.cutoff:
            raise ValueError("MST_679_CAUSAL_RELEASE_EVIDENCE")

    def snapshot(self, consumed: int, cutoff: datetime) -> SettlementLot668:
        return SettlementLot668(self.lot.proof.fill, self.release_session,
                                self.known_utc, consumed, cutoff)


@dataclass(frozen=True)
class SaleAllocation680:
    release: ShareRelease679
    shares: int

    def __post_init__(self) -> None:
        if type(self.release) is not ShareRelease679:
            raise ValueError("MST_680_EXACT_RELEASE")
        if type(self.shares) is not int or not 0 < self.shares <= self.release.lot.proof.fill.shares:
            raise ValueError("MST_680_EXPLICIT_ALLOCATION_QUANTITY")

    @property
    def acquisition_id(self) -> str:
        return self.release.lot.proof.fill.observation_id

    @property
    def cost(self) -> Fraction:
        lot = self.release.lot
        return lot.acquisition_cost * Fraction(self.shares, lot.proof.fill.shares)

    @property
    def risk(self) -> Fraction:
        return self.release.lot.risk.risk_per_share * self.shares

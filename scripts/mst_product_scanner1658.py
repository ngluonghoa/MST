"""On-demand product Scanner orchestration, owner scope 2026-11-11.
Injected source/evaluation ports are not live authorization or validated ranking.
No schedule, cache writes, watchlist edits, or trading.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
import re

from scripts.mst_market_scanner_manual_contract_lab import (
    FrozenScan, ScannerContractError, Security, freeze_manual_universe,
)

VN = timezone(timedelta(hours=7))
_DIGEST = re.compile(r"[0-9a-f]{64}")
_ID = re.compile(r"[A-Za-z0-9._:-]{1,128}")


def _utc(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is not timezone.utc:
        raise ScannerContractError("explicit UTC timestamp required")
    return value


def _digest(value: object) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class ProductScan:
    universe: FrozenScan
    as_of: datetime
    master_known_at: datetime
    master_digest: str
    provider: str
    policy_id: str
    scan_id: str


def prepare_manual_scan(*, trigger: str, source_revision: str, as_of: datetime,
                        master_known_at: datetime, exchanges: tuple[str, ...],
                        listings: list[dict], provider: str, policy_id: str,
                        max_d1_requests: int, candidate_limit: int) -> ProductScan:
    """Freeze PIT master and reviewed policy before any caller-controlled requests."""
    if (_utc(master_known_at) > _utc(as_of)
            or type(provider) is not str or not _ID.fullmatch(provider)
            or type(policy_id) is not str or not _ID.fullmatch(policy_id)
            or type(max_d1_requests) is not int or not 1 <= max_d1_requests <= 5000):
        raise ScannerContractError("manual scan scope invalid")
    frozen = freeze_manual_universe(trigger=trigger, source_revision=source_revision,
                                   as_of=as_of.astimezone(VN).date().isoformat(),
                                   exchanges=exchanges, listings=listings,
                                   candidate_limit=candidate_limit)
    if len(frozen.eligible) > max_d1_requests:
        raise ScannerContractError("D1 request budget exceeded")
    master_digest = _digest(sorted(listings, key=lambda row: (row["venue"], row["symbol"])))
    ident = _digest([frozen.scan_id, as_of.isoformat(), master_known_at.isoformat(),
                     master_digest, provider, policy_id])
    return ProductScan(frozen, as_of, master_known_at, master_digest, provider, policy_id, ident)

@dataclass(frozen=True)
class BroadFinding:
    security: Security
    provider: str
    policy_id: str
    known_at: datetime
    status: str
    evidence_digest: str
    rank_value: Decimal | None = None


@dataclass(frozen=True)
class BroadPass:
    scan: ProductScan
    findings: tuple[BroadFinding, ...]
    unavailable: tuple[Security, ...]


def _finding(scan: ProductScan, security: Security, value: BroadFinding) -> None:
    if (type(value) is not BroadFinding or value.security != security
            or value.provider != scan.provider or value.policy_id != scan.policy_id
            or _utc(value.known_at) > scan.as_of
            or value.status not in ("REVIEW_CANDIDATE", "NO_CANDIDATE", "ABSTAIN")
            or type(value.evidence_digest) is not str or not _DIGEST.fullmatch(value.evidence_digest)):
        raise ScannerContractError("D1 finding scope or evidence mismatch")
    if value.status == "REVIEW_CANDIDATE":
        if type(value.rank_value) is not Decimal or not value.rank_value.is_finite():
            raise ScannerContractError("reviewed rank input required")
    elif value.rank_value is not None:
        raise ScannerContractError("abstaining/no-candidate row must not rank")


def run_d1_discovery(scan: ProductScan, evaluate) -> BroadPass:
    """One call per eligible security; evaluator owns the approved D1 policy.
    None denotes unavailable data, not a fabricated score or a negative signal.
    """
    if type(scan) is not ProductScan or not callable(evaluate):
        raise ScannerContractError("manual scan/evaluation port required")
    findings, unavailable = [], []
    for security in scan.universe.eligible:
        value = evaluate(security, scan.as_of, scan.provider, scan.policy_id)
        if value is None:
            unavailable.append(security)
        else:
            _finding(scan, security, value)
            findings.append(value)
    return BroadPass(scan, tuple(findings), tuple(unavailable))

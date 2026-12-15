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

DEEP_TIMEFRAMES = ("M5", "M15", "M30", "H1", "H4", "D1")


def shortlist(pass_result: BroadPass) -> tuple[BroadFinding, ...]:
    """Rank only explicit reviewed-policy values; no inferred score or threshold."""
    if type(pass_result) is not BroadPass:
        raise ScannerContractError("D1 pass required")
    scan = pass_result.scan
    members = [r.security for r in pass_result.findings] + list(pass_result.unavailable)
    if len(members) != len(set(members)) or set(members) != set(scan.universe.eligible):
        raise ScannerContractError("D1 pass incomplete or duplicate")
    for row in pass_result.findings:
        _finding(scan, row.security, row)
    ranked = [row for row in pass_result.findings if row.status == "REVIEW_CANDIDATE"]
    # Stable two-pass ordering avoids Decimal negation/precision context changes.
    ranked.sort(key=lambda row: row.security)
    ranked.sort(key=lambda row: row.rank_value, reverse=True)
    return tuple(ranked[:scan.universe.candidate_limit])


@dataclass(frozen=True)
class FrameReview:
    timeframe: str
    closed_at: datetime
    known_at: datetime
    evidence_digest: str
    derived: bool


@dataclass(frozen=True)
class DeepFinding:
    broad: BroadFinding
    frames: tuple[FrameReview, ...]
    status: str


def run_deep_review(pass_result: BroadPass, evaluate, *, max_frame_requests: int) -> tuple[DeepFinding, ...]:
    """Review only shortlisted members. H4 evidence must be derived, never native."""
    selected = shortlist(pass_result)
    if (not callable(evaluate) or type(max_frame_requests) is not int
            or not 0 <= max_frame_requests <= 300
            or len(selected) * len(DEEP_TIMEFRAMES) > max_frame_requests):
        raise ScannerContractError("deep scan budget or port invalid")
    results = []
    for candidate in selected:
        frames = evaluate(candidate, pass_result.scan.as_of, DEEP_TIMEFRAMES)
        if frames is None:
            results.append(DeepFinding(candidate, (), "ABSTAIN"))
            continue
        if type(frames) is not tuple or len(frames) > len(DEEP_TIMEFRAMES):
            raise ScannerContractError("deep frame shape invalid")
        seen = set()
        for frame in frames:
            if (type(frame) is not FrameReview or frame.timeframe not in DEEP_TIMEFRAMES
                    or frame.timeframe in seen or type(frame.derived) is not bool
                    or (frame.timeframe == "H4" and not frame.derived)
                    or not _utc(frame.closed_at) <= _utc(frame.known_at) <= pass_result.scan.as_of
                    or type(frame.evidence_digest) is not str or not _DIGEST.fullmatch(frame.evidence_digest)):
                raise ScannerContractError("deep frame evidence invalid")
            seen.add(frame.timeframe)
        status = "REVIEW_ONLY" if seen == set(DEEP_TIMEFRAMES) else "ABSTAIN"
        results.append(DeepFinding(candidate, frames, status))
    return tuple(results)

def candidate_inbox(pass_result: BroadPass, deep: tuple[DeepFinding, ...], watchlist) -> dict:
    """Private UI payload; never enroll or mutate a Watchlist, never issue trades."""
    from scripts.mst_product_watchlist1654 import _rechecked
    frozen = _rechecked(watchlist)
    selected = shortlist(pass_result)
    if type(deep) is not tuple or tuple(row.broad for row in deep) != selected:
        raise ScannerContractError("candidate inbox does not match shortlist")
    enabled = {(s.venue, s.symbol) for s in frozen.enabled}
    paused = {(s.venue, s.symbol) for s in frozen.paused}
    rows = []
    for row in deep:
        key = (row.broad.security.venue, row.broad.security.symbol)
        rows.append({"venue": key[0], "symbol": key[1], "review_status": row.status,
                     "rank_value": str(row.broad.rank_value),
                     "d1_evidence": row.broad.evidence_digest,
                     "frame_evidence": {f.timeframe: f.evidence_digest for f in row.frames},
                     "membership": "ENABLED" if key in enabled else "PAUSED" if key in paused else "NOT_LISTED",
                     "watchlist_change": "USER_REVIEW_REQUIRED"})
    return {"scan_id": pass_result.scan.scan_id, "policy_id": pass_result.scan.policy_id,
            "unavailable_count": len(pass_result.unavailable), "candidates": rows,
            "watchlist_snapshot": frozen.snapshot_digest, "watchlist_writes": 0,
            "review_only": True, "trading_authorized": False}

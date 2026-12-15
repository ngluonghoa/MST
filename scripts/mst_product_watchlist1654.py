"""Product Watchlist control plane, owner-approved 2026-11-11.
Reads bounded private Sheet snapshots; no schedule, provider or cache write.
A Drive version is an observed revision, not independent signed highwater.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from scripts.mst_dynamic_watchlist_contract_lab import (
    FrozenWatchlist, RefreshPlan, WatchSecurity, WatchlistContractError,
    SHEET_HEADERS, freeze_sheet_values, plan_incremental_refresh,
)

WATCHLIST_RANGE = "Watchlist!A1:C1200"
MAX_GRID_ROWS = 1200


def decode_watchlist_values(reply: dict, *, revision: str, generation: int) -> FrozenWatchlist:
    """Consume the actual Sheets values API row shape, including an empty roster."""
    if (type(reply) is not dict or reply.get("range") != WATCHLIST_RANGE
            or reply.get("majorDimension") != "ROWS"):
        raise WatchlistContractError("watchlist range mismatch")
    values = reply.get("values")
    if (type(values) is not list or not 1 <= len(values) <= MAX_GRID_ROWS
            or values[0] != list(SHEET_HEADERS)):
        raise WatchlistContractError("watchlist sheet schema mismatch")
    rows = []
    for row in values[1:]:
        if type(row) is not list or len(row) > 3:
            raise WatchlistContractError("watchlist row shape invalid")
        if not row or all(type(v) is str and not v.strip() for v in row):
            continue
        if len(row) != 3:
            raise WatchlistContractError("watchlist incomplete row")
        symbol, venue, enabled = row
        if type(symbol) is not str or type(venue) is not str:
            raise WatchlistContractError("watchlist text identity required")
        if type(enabled) is bool:
            enabled = "TRUE" if enabled else "FALSE"
        if type(enabled) is not str:
            raise WatchlistContractError("watchlist explicit enabled required")
        rows.append([symbol, venue, enabled])
    return freeze_sheet_values(headers=SHEET_HEADERS, rows=rows,
                               source_revision=revision, generation=generation)

_DRIVE = "https://www.googleapis.com/drive/v3/files/"
_SHEETS = "https://sheets.googleapis.com/v4/spreadsheets/"
_ID = re.compile(r"[A-Za-z0-9_-]{8,160}\Z")


def _get_json(session, url: str, params: dict) -> dict:
    try:
        response = session.get(url, params=params, timeout=25, allow_redirects=False)
        if response.status_code == 200 and type(response.json()) is dict:
            return response.json()
    except Exception:
        pass
    raise WatchlistContractError("private watchlist GET failed closed")


def _sheet_version(session, sheet_id: str, parent_id: str) -> str:
    row = _get_json(session, _DRIVE + sheet_id, {
        "fields": "id,mimeType,parents,trashed,shared,ownedByMe,isAppAuthorized,version",
    })
    version = row.get("version")
    if (row.get("id") != sheet_id or row.get("parents") != [parent_id]
            or row.get("mimeType") != "application/vnd.google-apps.spreadsheet"
            or row.get("trashed") is not False or row.get("shared") is not False
            or row.get("ownedByMe") is not True or row.get("isAppAuthorized") is not True
            or type(version) is not str or not re.fullmatch(r"[1-9][0-9]{0,18}", version)):
        raise WatchlistContractError("private watchlist ownership/version unverified")
    return version


def read_private_watchlist(session, *, sheet_id: str, parent_id: str,
                           confirm: str) -> FrozenWatchlist:
    """GET only, on an independently authorized caller session; no token provisioning.
    FORMULA render avoids treating computed cells as user-selected literal membership.
    """
    if (confirm != "READ_WATCHLIST_ONLY"
            or any(type(v) is not str or not _ID.fullmatch(v) for v in (sheet_id, parent_id))):
        raise WatchlistContractError("explicit private watchlist read required")
    before = _sheet_version(session, sheet_id, parent_id)
    payload = _get_json(session, _SHEETS + sheet_id + "/values/Watchlist%21A1%3AC1200",
                        {"majorDimension": "ROWS", "valueRenderOption": "FORMULA"})
    after = _sheet_version(session, sheet_id, parent_id)
    if before != after:
        raise WatchlistContractError("watchlist changed during read")
    return decode_watchlist_values(payload, revision="drive-" + before, generation=int(before))

def _rechecked(snapshot: FrozenWatchlist) -> FrozenWatchlist:
    if type(snapshot) is not FrozenWatchlist:
        raise WatchlistContractError("frozen watchlist required")
    rows = [[s.symbol, s.venue, "TRUE"] for s in snapshot.enabled]
    rows += [[s.symbol, s.venue, "FALSE"] for s in snapshot.paused]
    expected = freeze_sheet_values(headers=SHEET_HEADERS, rows=rows,
                                   source_revision=snapshot.source_revision,
                                   generation=snapshot.generation)
    if expected != snapshot:
        raise WatchlistContractError("watchlist snapshot identity mismatch")
    return snapshot


def watchlist_delta(*, previous: FrozenWatchlist | None, current: FrozenWatchlist,
                    minimum_generation: int) -> RefreshPlan:
    """Use caller's independently maintained revision floor; never delete cache."""
    if type(minimum_generation) is not int or minimum_generation < 1:
        raise WatchlistContractError("explicit revision floor required")
    current = _rechecked(current)
    if current.generation < minimum_generation:
        raise WatchlistContractError("watchlist revision below floor")
    return plan_incremental_refresh(prior=None if previous is None else _rechecked(previous),
                                    current=current)

@dataclass(frozen=True)
class WatchlistWork:
    security: WatchSecurity
    provider: str
    action: str
    native_timeframes: tuple[str, ...]
    h4_derived_review: bool
    snapshot_digest: str


def plan_watchlist_work(*, previous: FrozenWatchlist | None, current: FrozenWatchlist,
                        minimum_generation: int, provider: str,
                        native_timeframes: tuple[str, ...], max_native_requests: int,
                        h4_derived_review: bool = False) -> tuple[WatchlistWork, ...]:
    """Plan only; source rights, H4 derivation and actual dispatcher are separate."""
    if (type(provider) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", provider)
            or type(native_timeframes) is not tuple or not native_timeframes
            or any(type(t) is not str or t not in ("M5","M15","M30","H1","D1") for t in native_timeframes)
            or len(set(native_timeframes)) != len(native_timeframes)
            or type(max_native_requests) is not int or not 0 <= max_native_requests <= 5000
            or type(h4_derived_review) is not bool):
        raise WatchlistContractError("explicit bounded source plan required")
    delta = watchlist_delta(previous=previous, current=current, minimum_generation=minimum_generation)
    if len(current.enabled) * len(native_timeframes) > max_native_requests:
        raise WatchlistContractError("watchlist refresh budget exceeded")
    return tuple(WatchlistWork(s, provider, action, native_timeframes, h4_derived_review,
                               current.snapshot_digest)
                 for action, members in (("BOOTSTRAP", delta.to_start),
                                         ("INCREMENTAL", delta.to_continue))
                 for s in members)

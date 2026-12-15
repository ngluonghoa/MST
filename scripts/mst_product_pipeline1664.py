"""Owner-approved product orchestration (P4/P5, source contract 05 §§2–4,17–18).
Existing V1.2 source and engine components remain authoritative.
No source grant, production schedule, cache write or live trade authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from html import escape

from scripts.mst_product_watchlist1654 import (
    _get_json, _sheet_version, _SHEETS, _ID, read_private_watchlist,
    WatchlistContractError, plan_watchlist_work, WatchlistWork,
)
from scripts.mst_product_backtest1662 import PinnedBacktestSource, BacktestSourceDenied
from swing_trading.market_data import Timeframe, InstrumentClass
from swing_trading.private_multitf_readiness import (
    BASELINE_CORE_TF, BaselineResolvedInputs, PrivateMultiTfDenied,
)
from swing_trading.replay_batch import replay_frame


def _grid_scope(session, sheet_id):
    response = _get_json(session, _SHEETS + sheet_id, {
        "fields": "spreadsheetId,sheets(properties(title,sheetType,gridProperties(rowCount,columnCount))"})
    sheets = response.get("sheets")
    if response.get("spreadsheetId") != sheet_id or type(sheets) is not list:
        raise WatchlistContractError("watchlist spreadsheet metadata mismatch")
    matches = [s["properties"] for s in sheets if type(s) is dict
               and type(s.get("properties")) is dict and s["properties"].get("title") == "Watchlist"]
    if len(matches) != 1:
        raise WatchlistContractError("exact watchlist grid required")
    p = matches[0]
    g = p.get("gridProperties")
    if (p.get("sheetType") != "GRID" or type(g) is not dict
            or type(g.get("rowCount")) is not int or g["rowCount"] != 1200
            or type(g.get("columnCount")) is not int or g["columnCount"] != 3):
        raise WatchlistContractError("watchlist grid changed; no truncated collection")
    return (g["rowCount"], g["columnCount"])


def read_complete_watchlist(session, *, sheet_id, parent_id, confirm):
    """Bind complete grid and values to one Drive version before planning work."""
    if confirm != "READ_WATCHLIST_ONLY" or any(type(v) is not str or not _ID.fullmatch(v)
                                              for v in (sheet_id, parent_id)):
        raise WatchlistContractError("explicit private watchlist read required")
    version = _sheet_version(session, sheet_id, parent_id)
    scope = _grid_scope(session, sheet_id)
    result = read_private_watchlist(session, sheet_id=sheet_id, parent_id=parent_id, confirm=confirm)
    if (_grid_scope(session, sheet_id) != scope
            or _sheet_version(session, sheet_id, parent_id) != version
            or result.source_revision != "drive-" + version):
        raise WatchlistContractError("watchlist grid or version drift")
    return result

@dataclass(frozen=True)
class InstrumentBinding:
    symbol: str
    venue: str
    instrument_id: str
    provider: str
    master_revision: str
    known_at: datetime


def _utc(t):
    if type(t) is not datetime or t.tzinfo is not timezone.utc:
        raise BacktestSourceDenied("explicit UTC cutoff required")
    return t


def bind_watchlist_work(work, bindings, *, cutoff, master_revision):
    """Only selected enabled members; no wildcard, venue inference or master fallback."""
    _utc(cutoff)
    if (type(work) is not tuple or type(bindings) is not tuple or len(bindings) > 5000
            or type(master_revision) is not str or not master_revision):
        raise BacktestSourceDenied("explicit pinned master required")
    index = {}
    for b in bindings:
        if (type(b) is not InstrumentBinding or not all(type(v) is str and v for v in
                (b.symbol,b.venue,b.instrument_id,b.provider))
                or b.master_revision != master_revision or _utc(b.known_at) > cutoff):
            raise BacktestSourceDenied("security master identity unverified")
        key = (b.venue,b.symbol,b.provider)
        if key in index:
            raise BacktestSourceDenied("ambiguous security master")
        index[key] = b
    out = []
    seen = set()
    for row in work:
        if type(row) is not WatchlistWork:
            raise BacktestSourceDenied("typed watchlist work required")
        key = (row.security.venue,row.security.symbol,row.provider)
        if key in seen or key not in index:
            raise BacktestSourceDenied("missing or duplicate watchlist binding")
        seen.add(key)
        out.append((row,index[key]))
    return tuple(out)

def baseline_inputs(source, *, cutoff, m5_armed):
    """Resolve exact V1.2 inventory at one cutoff; never expose future retrieval/verification.
    H4 remains separate review, never substituted for baseline W1/H1.
    """
    _utc(cutoff)
    if type(source) is not PinnedBacktestSource or type(m5_armed) is not bool:
        raise BacktestSourceDenied("pinned source and explicit M5 state required")
    frames = BASELINE_CORE_TF + ((Timeframe.M5,) if m5_armed else ())
    keys = tuple(k for k in source.keys if k.timeframe in frames and k.bar_start_utc <= cutoff)
    if any(k.instrument_class is not InstrumentClass.STOCK for k in keys):
        raise BacktestSourceDenied("stock analysis input required")
    keys_set = set(keys)
    rows = tuple(r for r in source.rows if r.market_bar_key in keys_set)
    resolved = replay_frame(keys,rows,cutoff)
    # Preserve missing/conflicting entries. Do not select a row whose observation
    # was known but not yet retrieved/verified: block the entire input.
    buckets = tuple((tf,tuple(x.resolution for x in resolved.bars
                             if x.resolution.market_bar_key.timeframe is tf)) for tf in frames)
    try:
        return BaselineResolvedInputs(source.instrument_id,source.exchange,cutoff,m5_armed,buckets)
    except PrivateMultiTfDenied as exc:
        raise BacktestSourceDenied("baseline input HOLD") from exc

from swing_trading.position_risk596 import evaluate_cross_zone598
from swing_trading.unified_mode459 import CandidateProfile459, EngineMode


def analyze_pinned_history(source, *, cutoff, m5_armed, profile):
    """Run the existing 16-zone variant engine; no thresholds inferred or promoted."""
    if type(profile) is not CandidateProfile459:
        raise BacktestSourceDenied("explicit candidate profile required")
    inputs = baseline_inputs(source,cutoff=cutoff,m5_armed=m5_armed)
    result = evaluate_cross_zone598(inputs,mode=EngineMode.RESEARCH,profile=profile)
    if result.action_eligible or result.decision != "NO_TRADE":
        raise BacktestSourceDenied("candidate engine authority drift")
    return inputs,result

@dataclass(frozen=True)
class WatchlistAnalysis:
    work: WatchlistWork
    binding: InstrumentBinding
    status: str
    inputs: object = None
    preview: object = None


def _source_scope(source, binding):
    if (type(source) is not PinnedBacktestSource or source.instrument_id != binding.instrument_id
            or source.exchange != binding.venue or source.provider != binding.provider):
        raise BacktestSourceDenied("loaded source identity mismatch")
    return source


def analyze_watchlist(*, previous, current, minimum_generation, provider, native_timeframes,
                      max_native_requests, bindings, master_revision, cutoff, load_history, profile):
    """One bounded per-enabled-member source load; injected loader owns authorization.
    Cache reuse/refresh and native entitlement are not inferred from this orchestration.
    """
    if not callable(load_history) or type(profile) is not CandidateProfile459:
        raise BacktestSourceDenied("explicit source loader and profile required")
    work = plan_watchlist_work(previous=previous,current=current,
        minimum_generation=minimum_generation,provider=provider,native_timeframes=native_timeframes,
        max_native_requests=max_native_requests)
    bound = bind_watchlist_work(work,bindings,cutoff=cutoff,master_revision=master_revision)
    out = []
    for job,binding in bound:
        source = load_history(job,binding,cutoff)
        if source is None:
            out.append(WatchlistAnalysis(job,binding,"HOLD_SOURCE_UNAVAILABLE"))
            continue
        _source_scope(source,binding)
        try:
            inputs,preview = analyze_pinned_history(source,cutoff=cutoff,
                         m5_armed="M5" in job.native_timeframes,profile=profile)
        except BacktestSourceDenied:
            out.append(WatchlistAnalysis(job,binding,"HOLD_INPUT"))
            continue
        out.append(WatchlistAnalysis(job,binding,"PRIVATE_CANDIDATE_REVIEW",inputs,preview))
    return tuple(out)

from swing_trading.locked_ui10_renderer import render_baseline_ui10_incomplete_html
from swing_trading.candidate_inventory589 import _requests589, _lanes589


@dataclass(frozen=True)
class PrivateReportLane:
    variant_scope: tuple[tuple[str,str,str], ...]
    html: str


def render_watchlist_reports(result, *, profile):
    """Preserve variant lanes, not last-wins collapsing; keep locked UI-1.0 unchanged."""
    if type(result) is not WatchlistAnalysis or type(profile) is not CandidateProfile459:
        raise BacktestSourceDenied("exact watchlist analysis/profile required")
    if result.status != "PRIVATE_CANDIDATE_REVIEW":
        return ()
    # Re-execute on exact inputs and verify same profile preview before rendering.
    actual = evaluate_cross_zone598(result.inputs,mode=EngineMode.RESEARCH,profile=profile)
    if actual != result.preview:
        raise BacktestSourceDenied("report analysis/profile mismatch")
    lanes = _lanes589(_requests589(profile.requests)) or ((),)
    return tuple(PrivateReportLane(tuple((r.zone_id,r.strategy.value,r.variant_id) for r in lane),
                render_baseline_ui10_incomplete_html(result.inputs,requests=lane)) for lane in lanes)

from scripts.mst_product_scanner1658 import FrameReview, DEEP_TIMEFRAMES, Security
from swing_trading.source_quality import ObservationOrigin


def _frame_digest(row):
    k = row.market_bar_key
    r = row.observation_revision
    parts = (row.observation_key.project_id,row.observation_key.provider_id,
             k.instrument_id,k.exchange,k.timeframe.value,k.session_period_id,
             k.bar_start_utc.isoformat(),k.price_basis.value,k.calendar_version,
             k.aggregation_policy_version,row.observation_key.origin.value,
             row.observation_key.source_stream_id,row.provenance.source_snapshot_id,
             r.source_revision_or_payload_digest,r.adjustment_revision,r.ingestion_revision,
             r.first_known_time_utc.isoformat(),row.retrieved_at_utc.isoformat(),
             row.verified_at_utc.isoformat(),row.raw_digest_sha256,row.normalized_digest_sha256)
    return sha256(json.dumps(parts,ensure_ascii=True,separators=(",",":")).encode("ascii")).hexdigest()


def latest_frame_row(source, binding, *, timeframe, cutoff):
    """Latest requested bar only; a missing/newer conflicting bar blocks fallback."""
    _source_scope(source,binding)
    _utc(cutoff)
    if timeframe not in DEEP_TIMEFRAMES:
        raise BacktestSourceDenied("unsupported Scanner timeframe")
    keys = tuple(k for k in source.keys if k.timeframe.value == timeframe and k.bar_start_utc <= cutoff)
    if not keys:
        return None
    latest = max(k.bar_start_utc for k in keys)
    candidates = tuple(k for k in keys if k.bar_start_utc == latest)
    if len(candidates) != 1:
        return None
    key = candidates[0]
    frame = replay_frame((key,),tuple(r for r in source.rows if r.market_bar_key == key),cutoff).bars[0]
    row = frame.resolution.selected
    if not frame.source_prerequisites_at(cutoff) or row is None:
        return None
    if timeframe == "H4" and row.observation_key.origin is not ObservationOrigin.DERIVED:
        return None
    return row


def scoped_frame_reviews(source,binding,*,cutoff):
    rows = []
    for tf in DEEP_TIMEFRAMES:
        r = latest_frame_row(source,binding,timeframe=tf,cutoff=cutoff)
        if r is not None:
            rows.append(FrameReview(tf,r.bar_end_utc,r.verified_at_utc,_frame_digest(r),
                                    r.observation_key.origin is ObservationOrigin.DERIVED))
    return tuple(rows)

from scripts.mst_product_scanner1658 import (
    ProductScan, BroadFinding, run_d1_discovery, run_deep_review, shortlist, candidate_inbox,
)


def run_source_scanner(scan, *, bindings, load_d1, load_deep, reviewed_rank,
                       max_frame_requests, watchlist):
    """Provider ports injected; D1 rank policy explicit, no implicit thresholds.
    Deep data requested for shortlisted members only; no automatic enrollment.
    """
    if type(scan) is not ProductScan or not all(callable(v) for v in (load_d1,load_deep,reviewed_rank)):
        raise BacktestSourceDenied("explicit manual Scanner source ports required")
    if type(bindings) is not tuple or len(bindings)>5000:
        raise BacktestSourceDenied("bounded Scanner master required")
    index = {}
    for b in bindings:
        if (type(b) is not InstrumentBinding or b.provider!=scan.provider
                or b.master_revision!=scan.universe.source_revision or _utc(b.known_at)>scan.as_of):
            raise BacktestSourceDenied("Scanner master binding mismatch")
        key=Security(b.venue,b.symbol)
        if key in index:
            raise BacktestSourceDenied("duplicate Scanner binding")
        index[key]=b
    if not set(scan.universe.eligible)<=set(index):
        raise BacktestSourceDenied("Scanner master coverage missing")
    def broad(security,cutoff,provider,policy):
        b=index[security]
        s=load_d1(b,cutoff)
        if s is None:
            return None
        row=latest_frame_row(s,b,timeframe="D1",cutoff=cutoff)
        if row is None:
            return None
        status,rank=reviewed_rank(row,policy)
        return BroadFinding(security,provider,policy,row.verified_at_utc,status,_frame_digest(row),rank)
    p=run_d1_discovery(scan,broad)
    def deep(candidate,cutoff,frames):
        b=index[candidate.security]
        s=load_deep(b,cutoff,frames)
        if s is None:
            return None
        return scoped_frame_reviews(s,b,cutoff=cutoff)
    reviews=run_deep_review(p,deep,max_frame_requests=max_frame_requests)
    return candidate_inbox(p,reviews,watchlist)

def render_scanner_inbox(inbox):
    """Private review-only HTML, not UI-1.0 alteration, signal or enrollment action."""
    if (type(inbox) is not dict or inbox.get("review_only") is not True
            or inbox.get("trading_authorized") is not False or inbox.get("watchlist_writes") != 0
            or type(inbox.get("candidates")) is not list or len(inbox["candidates"])>50):
        raise BacktestSourceDenied("private Scanner inbox required")
    def cell(v):
        return "<td>"+escape(str(v),quote=True)+"</td>"
    rows=[]
    for row in inbox["candidates"]:
        if (type(row) is not dict or row.get("review_status") not in ("REVIEW_ONLY","ABSTAIN")
                or row.get("membership") not in ("ENABLED","PAUSED","NOT_LISTED")
                or row.get("watchlist_change")!="USER_REVIEW_REQUIRED"):
            raise BacktestSourceDenied("invalid Scanner inbox row")
        rows.append("<tr>"+"".join(cell(row[k]) for k in
            ("symbol","venue","review_status","rank_value","membership"))+"</tr>")
    return ('<!doctype html><html lang="vi"><meta charset="utf-8"><title>MST Scanner</title>'
            '<main><h1>Scanner — PRIVATE REVIEW ONLY</h1><p>NO_TRADE · Không tự động thêm vào Watchlist.</p>'
            '<table><caption>Danh sách ứng viên chưa xác minh</caption><thead><tr>'
            '<th>Mã</th><th>Sàn</th><th>Trạng thái</th><th>Điểm theo chính sách</th><th>Watchlist</th>'
            '</tr></thead><tbody>'+"".join(rows)+'</tbody></table></main></html>')

from swing_trading.validation_replay461 import ValidationPlan461
from swing_trading.cross_zone_validation630 import replay_cross_zone630


def replay_pinned_candidates(source, *, plan, m5_armed):
    """Execute original cross-zone replay at frozen chronological cutoffs.
    Retain source conflicts; no simulated fills, OOS certification or P&L.
    """
    if type(source) is not PinnedBacktestSource or type(plan) is not ValidationPlan461 or type(m5_armed) is not bool:
        raise BacktestSourceDenied("pinned validation plan and source required")
    frames=BASELINE_CORE_TF+((Timeframe.M5,) if m5_armed else ())
    keys=tuple(k for k in source.keys if k.timeframe in frames)
    if not keys:
        raise BacktestSourceDenied("no baseline history in pinned inventory")
    key_set=set(keys)
    rows=tuple(r for r in source.rows if r.market_bar_key in key_set)
    result=replay_cross_zone630(plan,instrument_id=source.instrument_id,exchange=source.exchange,
              m5_armed=m5_armed,market_bar_keys=keys,source_rows=rows)
    if result.action_eligible:
        raise BacktestSourceDenied("unexpected validation authority")
    return result

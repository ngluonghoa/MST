"""Exact UTC transition for a candidate-only paired proof; no active routing change."""
from scripts.mst_ci_v2_requalification import BASE, SOURCE

UTC_BASE = "66caf5fee14e6ec94bbb75709592c29739a2b870"
UTC_SOURCE = "3f5a1da3d14468172f873bc0a8ee989f487c9995"
UTC_REPLAY = "b40f669c0eb81b01f722376a301899a4dc1bdec2"


def timing_source(actual, historical, *, requested, fixture_request, profile, git):
    """Historical timings are advisory; never accept changed source as old evidence."""
    if historical != SOURCE:
        raise ValueError("UTC_HISTORICAL_SOURCE")
    if requested is None:
        if actual != historical:
            raise ValueError("SOURCE_TREE_DRIFT")
        return historical
    if (requested != UTC_BASE or actual != UTC_SOURCE or fixture_request != BASE
            or profile is None):
        raise ValueError("UTC_CANDIDATE_IDENTITY")
    if git("merge-base", UTC_BASE, "HEAD") != UTC_BASE:
        raise ValueError("UTC_CANDIDATE_ANCESTRY")
    if (git("rev-parse", UTC_BASE + ":src") != UTC_SOURCE
            or git("rev-parse", "HEAD:src/swing_trading/replay.py") != UTC_REPLAY):
        raise ValueError("UTC_CANDIDATE_SOURCE")
    if git("status", "--porcelain", "--untracked-files=all", "--", "src", "tests"):
        raise ValueError("UTC_CANDIDATE_DIRTY")
    return historical

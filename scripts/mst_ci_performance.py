"""Read-only CI performance metrics. No acceptance, dispatch or cancellation authority."""
from dataclasses import dataclass
from math import isfinite
from statistics import median


def _number(x):
    return type(x) in (int, float) and isfinite(x) and x >= 0


def _positive_int(x):
    return type(x) is int and x > 0


@dataclass(frozen=True)
class Job:
    name: str
    created: float
    started: float
    ended: float
    needs: tuple[str, ...] = ()
    conclusion: str = "success"

    def valid(self):
        return (
            isinstance(self.name, str) and bool(self.name)
            and all(_number(t) for t in (self.created, self.started, self.ended))
            and self.created <= self.started <= self.ended
            and isinstance(self.needs, tuple)
            and all(isinstance(n, str) and n for n in self.needs)
            and len(set(self.needs)) == len(self.needs)
            and self.conclusion in ("success", "failure", "cancelled", "timed_out")
        )


def measure(jobs, origin):
    """Completed, non-skipped jobs and explicit expanded workflow dependencies.

    Queue is job creation to runner start; dispatch is dependency completion
    (or origin) to job creation. Critical chain is latest-finishing dependency
    traced from the latest-finishing job; never sum parallel wall times.
    """
    if not (_number(origin) and isinstance(jobs, tuple) and jobs
            and all(isinstance(j, Job) and j.valid() for j in jobs)):
        raise ValueError("PERF_JOB_INPUT")
    by_name = {j.name: j for j in jobs}
    if len(by_name) != len(jobs):
        raise ValueError("PERF_DUPLICATE_JOB")
    active = set()
    chains = {}

    def visit(name):
        if name in active or name not in by_name:
            raise ValueError("PERF_DEPENDENCY_GRAPH")
        if name in chains:
            return chains[name]
        active.add(name)
        j = by_name[name]
        for dep in j.needs:
            visit(dep)
        pred = max(j.needs, key=lambda n: (by_name[n].ended, n), default=None)
        ready = by_name[pred].ended if pred is not None else origin
        if ready > j.created:
            raise ValueError("PERF_DEPENDENCY_TIMING")
        prev = chains[pred] if pred is not None else ((), 0, 0, 0)
        val = (prev[0] + (name,), prev[1] + j.created - ready,
               prev[2] + j.started - j.created, prev[3] + j.ended - j.started)
        active.remove(name)
        chains[name] = val
        return val

    for j in jobs:
        visit(j.name)
    last = max(jobs, key=lambda j: (j.ended, j.name))
    chain, dispatch, queue, execution = chains[last.name]
    waits = tuple(j.started - j.created for j in jobs)
    return {
        "wall_seconds": last.ended - origin,
        "runner_seconds": sum(j.ended - j.started for j in jobs),
        "queue_job_seconds": sum(waits),
        "median_queue_seconds": median(waits),
        "max_queue_seconds": max(waits),
        "critical_chain": chain,
        "critical_dispatch_seconds": dispatch,
        "critical_queue_seconds": queue,
        "critical_execution_seconds": execution,
        "all_success": all(j.conclusion == "success" for j in jobs),
        "acceptance_authority": False,
    }


@dataclass(frozen=True)
class RunCost:
    run: int
    attempt: int
    tree: str
    wall: float
    runner: float
    queue: float
    conclusion: str

    def valid(self):
        return (_positive_int(self.run) and _positive_int(self.attempt)
                and isinstance(self.tree, str) and len(self.tree) == 40
                and all(c in "0123456789abcdef" for c in self.tree)
                and self.tree != "0" * 40
                and all(_number(t) for t in (self.wall, self.runner, self.queue))
                and self.conclusion in ("success", "failure", "cancelled", "timed_out"))


def replay_cost(original, replay):
    """Record actual requalification cost; equal tree is not proof of avoidability."""
    if not (isinstance(original, RunCost) and original.valid()
            and isinstance(replay, RunCost) and replay.valid()
            and (original.run, original.attempt) != (replay.run, replay.attempt)):
        raise ValueError("PERF_REPLAY_IDENTITY")
    return {
        "same_tree": original.tree == replay.tree,
        "original_wall_seconds": original.wall,
        "replay_wall_seconds": replay.wall,
        "replay_runner_seconds": replay.runner,
        "replay_queue_job_seconds": replay.queue,
        "replay_conclusion": replay.conclusion,
        "avoidable_cost_proven": False,
        "skip_exact_ci": False,
    }


def lane_advice(current, limit, queue_samples, *, high=180, low=30):
    """Bounded advice for optional future speculative lanes only.

    Limit is an independently observed/approved planning capacity, not an
    admission gate. Three completed samples minimum; hysteresis and one-lane
    changes avoid oscillation. No impact on required/active CI.
    """
    if not (_positive_int(current) and _positive_int(limit) and current <= limit
            and _number(high) and _number(low) and high > low
            and isinstance(queue_samples, tuple)
            and all(_number(x) for x in queue_samples)):
        raise ValueError("PERF_LANE_INPUT")
    suggested, reason = current, "INSUFFICIENT_SAMPLES"
    if len(queue_samples) >= 3:
        m = median(queue_samples[-3:])
        reason = "HOLD"
        if m >= high:
            suggested, reason = max(1, current - 1), "QUEUE_PRESSURE"
        elif m <= low:
            suggested, reason = min(limit, current + 1), "SPARE_CAPACITY"
    return {"optional_future_lanes": suggested, "reason": reason,
            "cancel_active": False, "block_required": False,
            "acceptance_authority": False}


@dataclass(frozen=True)
class Receipt:
    comment: int
    accepted_at: float
    checkpoints: tuple[int, ...]

    def valid(self):
        return (_positive_int(self.comment) and _number(self.accepted_at)
                and isinstance(self.checkpoints, tuple) and bool(self.checkpoints)
                and all(_positive_int(n) for n in self.checkpoints)
                and len(set(self.checkpoints)) == len(self.checkpoints))


def throughput(receipts, start, end):
    """Count unique independently verified functional receipts in [start, end)."""
    if not (_number(start) and _number(end) and start < end
            and isinstance(receipts, tuple)
            and all(isinstance(r, Receipt) and r.valid() for r in receipts)):
        raise ValueError("PERF_RECEIPT_INPUT")
    comments, checkpoints, count = set(), set(), 0
    for r in receipts:
        if r.comment in comments or checkpoints.intersection(r.checkpoints):
            raise ValueError("PERF_DUPLICATE_RECEIPT")
        comments.add(r.comment)
        checkpoints.update(r.checkpoints)
        if start <= r.accepted_at < end:
            count += len(r.checkpoints)
    return {"accepted": count, "elapsed_seconds": end - start,
            "accepted_per_minute": count * 60 / (end - start),
            "acceptance_authority": False}

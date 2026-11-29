"""Mandatory CI quality: fixed strict-mypy debt comparison and targeted mutants.

All inputs are tracked synthetic source; mutants never touch tracked files.
"""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = "b647f16b9ed71b2c54c4078550c4f74327a594eb"
PACKAGE = Path("src/swing_trading")
STRICT_ZERO = {"src/swing_trading/replay.py", "src/swing_trading/causal.py",
               "src/swing_trading/market_data.py"}
ORACLES = "test_mst_ci_mutation_oracles.MSTMutationOracles."
MUTANTS = (
    ("replay.py", "if next_time_utc < self.as_of_utc:", "if False:", "test_clock_rejects_backwards"),
    ("replay.py", "<= self.as_of_utc", "< self.as_of_utc", "test_clock_equal_known"),
    ("causal.py", "if self.first_known_time_utc < self.event_time_utc:", "if False:", "test_event_rejects_lookahead"),
    ("market_data.py", "self.quality is Quality.VERIFIED", "True", "test_unverified_never_eligible"),
    ("market_data.py", "and self.closure is BarClosure.CLOSED", "and True", "test_open_never_eligible"),
    ("market_data.py", "and self.bar_end_utc <= as_of_utc", "and True", "test_future_bar_never_eligible"),
    ("market_data.py", "and self.revision.first_known_time_utc <= as_of_utc", "and True", "test_future_revision_never_eligible"),
    ("market_data.py", "type(self.volume) is not int", "not isinstance(self.volume, int)", "test_bool_volume_rejected"),
    ("market_data.py", "or self.observed_minutes == self.expected_minutes)", "or True)", "test_partial_minutes_rejected"),
)


def run(args, cwd, env=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                          text=True, timeout=120, check=False)


def git(*args):
    exe = shutil.which("git")
    if exe is None:
        raise RuntimeError("Git unavailable")
    proc = run([exe, *args], ROOT)
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    return proc.stdout


def strict_errors(root):
    proc = run([sys.executable, "-m", "mypy", "--strict", "--python-version", "3.11",
                "--show-error-codes", "--no-error-summary", "--no-pretty",
                "--no-color-output", "--no-incremental", str(PACKAGE)], root)
    errors = Counter()
    for line in proc.stdout.splitlines():
        if ": error:" in line:
            match = re.fullmatch(r"(.+?):\d+(?::\d+)?: error: (.+)", line)
            if match is None:
                raise RuntimeError("Unparsed mypy error: " + line)
            errors[(match[1], match[2])] += 1
        elif line.strip() and ": note:" not in line:
            raise RuntimeError("Unexpected mypy output: " + line)
    if proc.stderr.strip() or proc.returncode not in (0, 1) or bool(errors) != bool(proc.returncode):
        raise RuntimeError("Mypy infrastructure or parser failure: " + proc.stderr + proc.stdout)
    return errors


def encode(errors):
    return [{"file": path, "diagnostic": message, "count": count}
            for (path, message), count in sorted(errors.items())]


def types():
    with tempfile.TemporaryDirectory(prefix="mst-type-baseline-") as tmp:
        baseline = Path(tmp)
        paths = git("ls-tree", "-r", "--name-only", BASE, "--", str(PACKAGE)).splitlines()
        if not paths or git("rev-parse", BASE).strip() != BASE:
            raise RuntimeError("Missing pinned baseline")
        for name in paths:
            path = Path(name)
            if path.suffix != ".py":
                continue
            if not path.is_relative_to(PACKAGE) or ".." in path.parts:
                raise RuntimeError("Unexpected source path")
            dest = baseline / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(git("show", BASE + ":" + name), encoding="utf-8")
        old = strict_errors(baseline)
        new = strict_errors(ROOT)
    added = new - old
    scoped = {key: count for key, count in new.items() if key[0] in STRICT_ZERO}
    receipt = {"baseline_sha": BASE, "baseline_errors": sum(old.values()),
               "current_errors": sum(new.values()), "baseline": encode(old),
               "current": encode(new), "new_errors": encode(added),
               "strict_zero_scope": sorted(STRICT_ZERO), "scope_errors": encode(scoped),
               "full_strict_clean": not new}
    (ROOT / ".ci-mst-types.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print("MST_MYPY_COUNTS", sum(old.values()), sum(new.values()), "NEW", sum(added.values()))
    if added or scoped:
        raise RuntimeError("Strict typing regression or zero-error scope failure: " + str(added) + str(scoped))


def mutation():
    if len(MUTANTS) != 9 or len(set(MUTANTS)) != 9:
        raise RuntimeError("Mutation inventory drift")
    receipts = []
    with tempfile.TemporaryDirectory(prefix="mst-ci-mutants-") as tmp:
        work = Path(tmp)
        src = work / "src" / "swing_trading"
        shutil.copytree(ROOT / PACKAGE, src, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        env = dict(os.environ, PYTHONPATH=os.pathsep.join((str(work / "src"), str(ROOT / "tests"))),
                   PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
        probe = run([sys.executable, "-c", "import swing_trading; print(swing_trading.__file__)"], work, env)
        if probe.returncode or Path(probe.stdout.strip()).resolve() != src / "__init__.py":
            raise RuntimeError("Mutation source isolation failure")
        control = run([sys.executable, "-m", "unittest", "-v", ORACLES.rstrip(".")], work, env)
        if control.returncode or "Ran 9 tests" not in control.stderr or "\nOK\n" not in control.stderr:
            raise RuntimeError("Control suite failed: " + control.stderr)
        for module, anchor, altered, test in MUTANTS:
            path = src / module
            original = path.read_text(encoding="utf-8")
            if original.count(anchor) != 1 or anchor == altered:
                raise RuntimeError("Mutation anchor drift: " + test)
            mutated = original.replace(anchor, altered, 1)
            compile(mutated, str(path), "exec")
            try:
                path.write_text(mutated, encoding="utf-8")
                result = run([sys.executable, "-m", "unittest", "-v", ORACLES + test], work, env)
                # Only an actual assertion failure in the selected test is a kill.
                killed = (result.returncode == 1 and "Ran 1 test" in result.stderr and
                          "FAIL: " + test + " (" in result.stderr and "FAILED (failures=1)" in result.stderr)
                if not killed:
                    raise RuntimeError("Survived or invalid mutant: " + test + result.stderr)
                receipts.append({"module": module, "test": test, "outcome": "KILLED"})
            finally:
                path.write_text(original, encoding="utf-8")
    receipt = {"sentinels": len(MUTANTS), "killed": len(receipts), "results": receipts,
               "tracked_files_mutated": 0, "full_project_mutation_score_measured": False}
    (ROOT / ".ci-mst-mutation.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print("MST_TARGETED_MUTATION_PASS", len(receipts), "/", len(MUTANTS))


if __name__ == "__main__":
    {"types": types, "mutation": mutation}[sys.argv[1]]()

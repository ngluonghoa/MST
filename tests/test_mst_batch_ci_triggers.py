"""Guard the Batch-native event routing without reducing required jobs."""
from pathlib import Path
import re
import unittest


class BatchCITriggerTests(unittest.TestCase):
    def test_exact_official_branch_filter_preserves_all_other_pushes(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        triggers = workflow.split("permissions:", 1)[0]
        self.assertIn("  push:\n", triggers)
        self.assertIn("    branches-ignore:\n      - 'batch-native/mst-[0-9]+-[0-9]+-[0-9]+-[0-9]+'\n", triggers)
        self.assertIn("    tags:\n      - '**'\n", triggers)
        self.assertIn("  pull_request:\n", triggers)
        # GitHub documents + as repeating the preceding character class.
        pattern = re.compile(r"batch-native/mst-[0-9]+-[0-9]+-[0-9]+-[0-9]+")
        for name in ("batch-native/mst-508-001-1039-1048", "batch-native/mst-9999-012-12345-12354"):
            self.assertIsNotNone(pattern.fullmatch(name))
        for name in ("main", "mst/ordinary", "batch-native/mst-508-001-1039-1048-staging",
                     "batch-native/mst-508-001-1039-1048-staging-h3",
                     "batch-native/mst-508-001-1039-1048-staging-typing",
                     "batch-native/mst-508-001-1039-1048-other"):
            self.assertIsNone(pattern.fullmatch(name))

    def test_full_required_job_names_and_independent_main_publisher(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        for marker in ('  unittest:', 'python-version: ["3.11", "3.12"]',
                       'fail-fast: false', 'name: Contract, source-boundary and wheel checks',
                       'python -m scripts.mst_coverage_gate', 'python -m scripts.mst_ci_quality types',
                       'python -m scripts.mst_ci_quality mutation', 'python -m scripts.mst_ci_status publish',
                       "github.event_name == 'push' && github.ref == 'refs/heads/main'",
                       "github.event_name == 'pull_request'", 'python -m scripts.mst_ci_status diagnose'):
            self.assertIn(marker, workflow)

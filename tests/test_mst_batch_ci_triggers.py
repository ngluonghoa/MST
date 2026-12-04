"""Guard the Batch-native event routing without reducing required jobs."""
from pathlib import Path
import re
import unittest


class BatchCITriggerTests(unittest.TestCase):
    def assert_exact_event_declaration(self, workflow: str) -> None:
        # Match the entire declaration, not substrings that can coexist with
        # extra event, branch, tag, type or path filters. Comments are inert.
        self.assertEqual(len(re.findall(r"""(?m)^(?:on|'on'|"on")[ \t]*:""", workflow)), 1)
        self.assertEqual(len(re.findall(r"""(?m)^(?:permissions|'permissions'|"permissions")[ \t]*:""", workflow)), 1)
        self.assertEqual(workflow.count("\non:\n"), 1)
        self.assertEqual(workflow.count("\npermissions:\n"), 1)
        block = workflow.split("\non:\n", 1)[1].split("\npermissions:\n", 1)[0]
        declaration = "\n".join(line for line in block.splitlines()
                                if line.strip() and not line.lstrip().startswith("#"))
        self.assertEqual(declaration,
                         "  push:\n"
                         "    branches-ignore:\n"
                         "      - 'batch-native/mst-[0-9]+-[0-9]+-[0-9]+-[0-9]+'\n"
                         "    tags:\n"
                         "      - '**'\n"
                         "  pull_request:")

    def test_exact_official_branch_filter_preserves_all_other_pushes(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        self.assert_exact_event_declaration(workflow)
        # GitHub documents + as repeating the preceding character class.
        pattern = re.compile(r"batch-native/mst-[0-9]+-[0-9]+-[0-9]+-[0-9]+")
        for name in ("batch-native/mst-508-001-1039-1048", "batch-native/mst-9999-012-12345-12354"):
            self.assertIsNotNone(pattern.fullmatch(name))
        for name in ("main", "mst/ordinary", "batch-native/mst-508-001-1039-1048-staging",
                     "batch-native/mst-508-001-1039-1048-staging-h3",
                     "batch-native/mst-508-001-1039-1048-staging-typing",
                     "batch-native/mst-508-001-1039-1048-other"):
            self.assertIsNone(pattern.fullmatch(name))

    def test_extra_or_changed_event_routes_fail_closed(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        self.assert_exact_event_declaration(workflow)
        changes = (
            ("  pull_request:\n", "  pull_request:\n    paths: ['src/**']\n"),
            ("  pull_request:\n", "  pull_request:\n    types: [opened]\n"),
            ("  pull_request:\n", "  pull_request:\n  workflow_dispatch:\n"),
            ("  pull_request:\n", "  pull_request:\n  schedule:\n    - cron: '0 0 * * *'\n"),
            ("    tags:\n", "    paths-ignore: ['tests/**']\n    tags:\n"),
            ("      - '**'\n", "      - 'v*'\n"),
            ("    branches-ignore:\n", "    branches-ignore:\n      - 'main'\n"),
            ("    branches-ignore:\n", "    branches:\n"),
            ("\npermissions:\n", "\non:\n  push:\n\npermissions:\n"),
            ("\npermissions:\n", "\n' on ':\n  push:\n\npermissions:\n"),
        )
        for before, after in changes:
            with self.subTest(after=after):
                self.assertIn(before, workflow)
                with self.assertRaises(AssertionError):
                    self.assert_exact_event_declaration(workflow.replace(before, after, 1))

    def test_full_required_job_names_and_independent_main_publisher(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        for marker in ('  unittest:', 'python-version: ["3.11", "3.12"]',
                       'fail-fast: false', 'name: Contract, source-boundary and wheel checks',
                       'python -m scripts.mst_coverage_gate', 'python -m scripts.mst_ci_quality types',
                       'python -m scripts.mst_ci_quality mutation', 'python -m scripts.mst_ci_status publish',
                       "github.event_name == 'push' && github.ref == 'refs/heads/main'",
                       "github.event_name == 'pull_request'", 'python -m scripts.mst_ci_status diagnose'):
            self.assertIn(marker, workflow)

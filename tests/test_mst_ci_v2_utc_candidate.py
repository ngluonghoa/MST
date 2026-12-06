"""Fail closed on candidate bridge drift; no official hybrid authorization."""
import unittest
from unittest.mock import Mock
from scripts.mst_ci_v2_requalification import BASE, SOURCE
from scripts.mst_ci_v2_utc_candidate import UTC_BASE, UTC_SOURCE, UTC_REPLAY, timing_source


class UTCRequalificationTests(unittest.TestCase):
    def test_normal_path_unchanged(self):
        git = Mock()
        self.assertEqual(timing_source(SOURCE, SOURCE, requested=None, fixture_request=BASE, profile=None, git=git), SOURCE)
        with self.assertRaisesRegex(ValueError, "SOURCE_TREE_DRIFT"):
            timing_source(UTC_SOURCE, SOURCE, requested=None, fixture_request=BASE, profile="pin", git=git)
        git.assert_not_called()

    def test_exact_candidate_only(self):
        git = Mock(side_effect=[UTC_BASE, UTC_SOURCE, UTC_REPLAY, ""])
        self.assertEqual(timing_source(UTC_SOURCE, SOURCE, requested=UTC_BASE, fixture_request=BASE, profile="pin", git=git), SOURCE)

    def test_bad_identity(self):
        for actual, historical, requested, fixture, profile in [
            (SOURCE, SOURCE, UTC_BASE, BASE, "pin"),
            (UTC_SOURCE, "a"*40, UTC_BASE, BASE, "pin"),
            (UTC_SOURCE, SOURCE, "a"*40, BASE, "pin"),
            (UTC_SOURCE, SOURCE, UTC_BASE, None, "pin"),
            (UTC_SOURCE, SOURCE, UTC_BASE, BASE, None),
        ]:
            git = Mock()
            with self.subTest(actual=actual, requested=requested), self.assertRaises(ValueError):
                timing_source(actual, historical, requested=requested, fixture_request=fixture, profile=profile, git=git)
            git.assert_not_called()

    def test_bad_native_evidence(self):
        for values, reason in [
            (["a"*40], "UTC_CANDIDATE_ANCESTRY"),
            ([UTC_BASE, "a"*40], "UTC_CANDIDATE_SOURCE"),
            ([UTC_BASE, UTC_SOURCE, "a"*40], "UTC_CANDIDATE_SOURCE"),
            ([UTC_BASE, UTC_SOURCE, UTC_REPLAY, "?? tests/x"], "UTC_CANDIDATE_DIRTY"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                timing_source(UTC_SOURCE, SOURCE, requested=UTC_BASE, fixture_request=BASE, profile="pin", git=Mock(side_effect=values))

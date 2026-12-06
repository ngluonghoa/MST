"""Negative tests for the explicit requalification candidate."""
import unittest
from unittest.mock import Mock
from scripts.mst_ci_v2_requalification import BASE, PATH, OLD, NEW, SOURCE, qualification_pins


class RequalificationTests(unittest.TestCase):
    def setUp(self):
        self.pins = {PATH: OLD, "tests/other.py": "a" * 40}

    def test_default_does_not_substitute_or_read_git(self):
        git = Mock()
        self.assertEqual(qualification_pins(self.pins, requested=None, source_tree="different", git=git), self.pins)
        git.assert_not_called()

    def test_explicit_exact_qualification_preserves_original_and_other_pins(self):
        git = Mock(side_effect=[BASE, NEW])
        result = qualification_pins(self.pins, requested=BASE, source_tree=SOURCE, git=git)
        self.assertEqual(result, {PATH: NEW, "tests/other.py": "a" * 40})
        self.assertEqual(self.pins[PATH], OLD)

    def test_bad_identity_rejected_before_git(self):
        for requested, source, pins in [("", SOURCE, self.pins), ("b"*40, SOURCE, self.pins),
                                          (BASE, "b"*40, self.pins), (BASE, SOURCE, {PATH: NEW})]:
            git = Mock()
            with self.subTest(requested=requested, source=source), self.assertRaisesRegex(ValueError, "REQUALIFICATION_IDENTITY"):
                qualification_pins(pins, requested=requested, source_tree=source, git=git)
            git.assert_not_called()

    def test_wrong_ancestry_or_blob_rejected(self):
        for values, message in [(["b"*40], "REQUALIFICATION_ANCESTRY"), ([BASE, OLD], "REQUALIFICATION_BLOB")]:
            with self.subTest(values=values), self.assertRaisesRegex(ValueError, message):
                qualification_pins(self.pins, requested=BASE, source_tree=SOURCE, git=Mock(side_effect=values))

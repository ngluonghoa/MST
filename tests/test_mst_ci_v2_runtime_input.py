import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

from scripts.mst_ci_v2_profile import build, digest, encoded
from scripts.mst_ci_v2_runtime_input import runtime_history


class RuntimeTimingInputTests(unittest.TestCase):
    def setUp(self):
        self.groups = {'test_a': ['a#1'], 'test_b': ['b#1']}
        self.inventory = ['a#1', 'b#1']
        self.source = 'a' * 40
        self.manifest = encoded({'test_blob_pins': {'tests/test_a.py': 'b'*40,
                                                     'tests/test_b.py': 'c'*40},
                                 'source_tree': self.source,
                                 'inventory_sha256': digest(self.inventory)})
        self.history = {'groups': self.groups, 'inventory': self.inventory,
                        'warm_ms': {'test_a': 10, 'test_b': 20},
                        'cold_ms': {'test_a': 30, 'test_b': 40}}
        self.archive = Mock(return_value={'3.11': self.history, '3.12': self.history})
        self.raw = encoded(build(self.archive.return_value, self.manifest))
        self.pin = sha256(self.raw).hexdigest()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'profile.json'
        self.path.write_bytes(self.raw)

    def load(self, **kwargs):
        args = dict(archive_history=self.archive, manifest_bytes=self.manifest,
                    source_tree=self.source, version='3.11', inventory=self.inventory,
                    groups=self.groups)
        args.update(kwargs)
        return runtime_history(**args)

    def test_default_reads_archive_only(self):
        self.assertEqual(self.load(), self.history)
        self.archive.assert_called_once_with()

    def test_pinned_profile_does_not_read_archive(self):
        self.assertEqual(self.load(profile=self.path, profile_pin=self.pin), self.history)
        self.archive.assert_not_called()

    def test_fresh_new_module_preserves_historical_inputs(self):
        self.assertEqual(self.load(profile=self.path, profile_pin=self.pin,
                                   inventory=['a#1','n#1','b#1'],
                                   groups=dict(self.groups, test_new=['n#1'])), self.history)
        self.archive.assert_not_called()

    def test_partial_or_malformed_pin_rejected(self):
        for kwargs in ({'profile': self.path}, {'profile_pin': self.pin},
                       {'profile': self.path, 'profile_pin': 'x'*64}):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, 'RUNTIME_PROFILE_PAIR'):
                self.load(**kwargs)
        self.archive.assert_not_called()

    def test_invalid_pin_never_falls_back(self):
        with self.assertRaisesRegex(ValueError, 'PROFILE_PIN'):
            self.load(profile=self.path, profile_pin='0'*64)
        self.archive.assert_not_called()

    def test_source_and_inventory_drift_rejected(self):
        for kwargs in ({'source_tree': 'd'*40}, {'inventory': list(reversed(self.inventory))}):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, 'PROFILE_(IDENTITY|DISCOVERY)'):
                self.load(profile=self.path, profile_pin=self.pin, **kwargs)
        self.archive.assert_not_called()

    def test_non_regular_or_symlink_profile_rejected(self):
        link = self.path.with_name('link.json')
        link.symlink_to(self.path)
        for path in (link, self.path.parent, self.path.with_name('missing.json')):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'RUNTIME_PROFILE_FILE'):
                self.load(profile=path, profile_pin=self.pin)
        self.archive.assert_not_called()


if __name__ == '__main__':
    unittest.main()

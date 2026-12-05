"""Explicit portable timing input for the isolated V2 worker; no approval authority."""
from pathlib import Path
import re

from scripts.mst_ci_v2_profile import restore


def runtime_history(archive_history, manifest_bytes, source_tree, version,
                    inventory, groups, *, profile=None, profile_pin=None):
    """Use historical archives by default; a supplied profile must be exactly pinned.

    The caller still verifies source and fixture identity and rebuilds fresh
    discovery. An invalid explicit profile fails closed, not silently reused.
    No active profile or official CI configuration is selected here.
    """
    if profile is None:
        if profile_pin is not None:
            raise ValueError('RUNTIME_PROFILE_PAIR')
        return archive_history()[version]
    if not isinstance(profile_pin, str) or re.fullmatch(r'[0-9a-f]{64}', profile_pin) is None:
        raise ValueError('RUNTIME_PROFILE_PAIR')
    path = Path(profile)
    if not path.is_file() or path.is_symlink():
        raise ValueError('RUNTIME_PROFILE_FILE')
    return restore(path.read_bytes(), profile_pin, manifest_bytes, source_tree,
                   version, inventory, groups)

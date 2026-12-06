"""Collect exact same-attempt V2 outer receipts without accepting them."""
from pathlib import Path
import sys
from scripts.mst_ci_v2_plan import require


def collect(root, dest, identity, version):
    require(version in ("3.11", "3.12") and identity["python"] == version, "V2_COLLECT_PYTHON")
    for k in ("run", "attempt"):
        require(type(identity[k]) is str and identity[k].isascii() and
                identity[k].isdigit() and int(identity[k]) > 0, "V2_COLLECT_IDENTITY")
    prefix = f"mst-v2-shadow-{identity['run']}-{identity['attempt']}-{version}-"
    folders = {str(i): root / (prefix + str(i)) for i in range(4)}
    require(root.is_dir() and not root.is_symlink() and set(root.iterdir()) == set(folders.values()),
            "V2_COLLECT_SET")
    require(not dest.exists() and not dest.is_symlink(), "V2_COLLECT_DEST")
    for folder in folders.values():
        require(folder.is_dir() and not folder.is_symlink(), "V2_COLLECT_FOLDER")
    dest.mkdir()
    for part, folder in folders.items():
        folder.rename(dest / part)


if __name__ == "__main__":
    from scripts.mst_ci_shard_benchmark import identity
    if len(sys.argv) != 4:
        raise SystemExit("usage: mst_ci_v2_collect PYTHON INPUT OUTPUT")
    collect(Path(sys.argv[2]), Path(sys.argv[3]), identity(), sys.argv[1])

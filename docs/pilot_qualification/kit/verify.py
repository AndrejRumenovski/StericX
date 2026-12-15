"""Check the exact file set and digests after trusting the archive hash."""

import hashlib
import json
from pathlib import Path

HOLD = "NOT CLEARED FOR EXTERNAL DISTRIBUTION"


def main():
    base = Path(__file__).resolve().parent
    files = {}
    for path in base.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise SystemExit("Unexpected link or special file")
        if path.is_file() and path != base / "manifest.json":
            files[path.relative_to(base).as_posix()] = dict(
                bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
    manifest = json.loads((base / "manifest.json").read_text())
    if (
        manifest["restriction"] != HOLD
        or files != manifest["files"]
        or not (base / "stericx").stat().st_mode & 0o100
    ):
        raise SystemExit("File set, executable mode, restriction or digest mismatch")
    print(f"{HOLD} · {len(files)} payload files verified")


if __name__ == "__main__":
    main()

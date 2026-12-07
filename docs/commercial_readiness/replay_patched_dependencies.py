"""Replay sealed scientific inputs with an explicitly reviewed dependency patch.

The historical helpers, requests, reference results and private observer remain
unchanged. Only the adapter's serde_json registry package is advanced from
1.0.151 to 1.0.157, matching the production security update. Every other field
of that package except its version and registry checksum must be identical.
The original dependency equality check still runs; this controller is included
in the build's hashed helper snapshot and must also be used for observation.
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import replay_scientific_remediation as replay  # noqa: E402

original_bind = replay.bind_observer_dependencies
original_helpers = replay.executing_helpers


def patched_dependencies(cargo, lock, source_lock, prefix):
    cargo, lock, adjustments = original_bind(cargo, lock, source_lock, prefix)
    old = next(p for p in tomllib.loads(lock)["package"] if p["name"] == "serde_json")
    new = next(
        p for p in tomllib.loads(source_lock)["package"] if p["name"] == "serde_json"
    )
    assert old["version"] == "1.0.151" and new["version"] == "1.0.157"
    assert {k: v for k, v in old.items() if k not in {"version", "checksum"}} == {
        k: v for k, v in new.items() if k not in {"version", "checksum"}
    }
    pin = 'version = "=1.0.151"'
    assert cargo.count(pin) == 1
    cargo = cargo.replace(pin, 'version = "=1.0.157"')
    pattern = r'(?ms)^\[\[package\]\]\nname = "serde_json"\n.*?(?=^\[\[package\]\]|\Z)'
    replacement = re.search(pattern, source_lock).group()
    lock, count = re.subn(pattern, lambda _: replacement, lock)
    assert count == 1
    adjustments.append(
        dict(
            crate="serde_json",
            previous=old,
            replacement=new,
            reason="RUSTSEC-2026-0649 and RUSTSEC-2026-0650; no observer code change",
        )
    )
    return cargo, lock, adjustments


if __name__ == "__main__":
    replay.bind_observer_dependencies = patched_dependencies
    replay.executing_helpers = lambda: [*original_helpers(), Path(__file__).resolve()]
    replay.main()

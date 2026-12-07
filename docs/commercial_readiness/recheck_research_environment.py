"""Repeat locked ablation in a patched environment without replacing evidence."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import electronic_ablation as ablation


def main():
    root = Path(__file__).resolve().parents[2]
    base = root / ".stericx/commercial_readiness/research_environment_recheck"
    base.mkdir(exist_ok=False)
    (base / "results").mkdir()
    shutil.copyfile(
        ablation.DOC / "ELECTRONIC_ABLATION_PROTOCOL.md",
        base / "ELECTRONIC_ABLATION_PROTOCOL.md",
    )
    ablation.DOC = base
    ablation.OUTPUT = base / "run"
    ablation.main()
    previous_path = root / "docs/commercial_readiness/results/electronic_ablation.json"
    current_path = base / "results/electronic_ablation.json"
    previous = json.loads(previous_path.read_text())
    current = json.loads(current_path.read_text())
    compared = sorted(set(previous) - {"prefit_lock", "wall_s"})
    changed = [key for key in compared if previous[key] != current[key]]
    result = dict(
        exact=not changed,
        changed_sections=changed,
        compared_sections=compared,
        current_environment=current["prefit_lock"],
        reports={
            str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [previous_path, current_path]
        },
    )
    destination = (
        root / "docs/commercial_readiness/results/security/research_recheck.json"
    )
    with destination.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    if changed:
        raise ValueError(f"Research outputs changed: {changed}")


if __name__ == "__main__":
    main()

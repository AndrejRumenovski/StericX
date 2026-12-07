"""Bind every frozen public declaration to the reviewed feature decisions."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/commercial_readiness"
BASELINE = "bcc9ab6c0908e803d294f50d790f099ff23e31d1"
CLASSES = {
    "inputs": "A",
    "donor": "B",
    "sterimol": "A",
    "continuous_sterimol": "B",
    "volume": "A",
    "continuous_volume": "B",
    "certified": "A",
    "profiles": "A",
    "pyramidalization": "B",
    "coordination": "A",
    "ensemble": "A",
    "populations": "B",
    "density": "C",
    "electronic": "A",
    "features": "A",
    "python": "A",
    "adapters": "C",
    "kinetics": "B",
    "models": "D",
    "reliability": "D",
    "storage": "D",
    "library_cli": "B",
    "profiling": "C",
    "research_assets": "D",
    "exports": "A",
}
PREFIXES = {
    "src/coordination.rs": "coordination",
    "src/density/": "density",
    "src/electronic/": "electronic",
    "src/featurization": "features",
    "src/ensemble/population.rs": "populations",
    "src/ensemble/": "ensemble",
    "src/geometry/continuous_volume/": "certified",
    "src/geometry/continuous_volume.rs": "continuous_volume",
    "src/geometry/continuous_sterimol.rs": "continuous_sterimol",
    "src/geometry/buried_volume.rs": "volume",
    "src/geometry/sterimol.rs": "sterimol",
    "src/geometry/donor.rs": "donor",
    "src/geometry/xyz.rs": "inputs",
    "src/geometry/pyramidalization.rs": "pyramidalization",
    "src/geometry/mod.rs": "exports",
    "src/kinetics/": "kinetics",
    "src/model/": "models",
    "src/reliability.rs": "reliability",
    "src/storage/": "storage",
    "src/profiles.rs": "profiles",
    "src/profiling.rs": "profiling",
    "src/lib.rs": "exports",
    "python/stericx/": "python",
}
MODULES = {
    "coordination": "coordination",
    "electronic": "electronic",
    "featurization": "features",
    "reliability": "reliability",
    "density": "density",
    "ensemble": "ensemble",
    "geometry": "inputs",
    "kinetics": "kinetics",
    "model": "models",
    "profiles": "profiles",
    "profiling": "profiling",
    "storage": "storage",
}


def group(row):
    path, declaration = row["path"], row["declaration"]
    if path == "src/lib.rs":
        module = re.search(r"pub (?:mod|use) (\w+)", declaration)
        if module:
            return MODULES[module[1]]
    if path == "src/ensemble/mod.rs" and re.search(r"Energy|fn validate", declaration):
        return "populations"
    if path == "src/geometry/buried_volume.rs":
        if re.search(
            r"Certified|certified|compute_regions|compute_radius_profile", declaration
        ):
            return "certified"
        if re.search(r"coordination_center|bonded_neighbors", declaration):
            return "donor"
    if path.startswith("python/stericx/"):
        if "assess_feature_domain" in declaration:
            return "reliability"
        if re.search(r"from_rdkit|to_pandas|to_numpy", declaration):
            return "adapters"
        if re.search(
            r"class (Energy|Boltzmann|SuppliedWeights|Population)\b|set_energies",
            declaration,
        ):
            return "populations"
        if "molecular_feature" in declaration:
            return "features"
        if "Density" in declaration:
            return "density"
    for prefix, name in PREFIXES.items():
        if path.startswith(prefix):
            return name
    raise ValueError(f"Unreviewed declaration: {row}")


def decision(name):
    if CLASSES[name] == "D":
        return (
            "Retain scientific behavior and evidence; isolate from production "
            "with research feature or archive boundary."
        )
    if name == "exports":
        return (
            "Retain compatibility export; scientific support and availability "
            "inherit the exported target."
        )
    if CLASSES[name] == "C":
        return (
            "Retain explicitly selected optional capability; "
            "no mandatory heavyweight dependency."
        )
    return (
        "Retain within the documented scientific/input scope; "
        "no default numerical change."
    )


def main():
    baseline_path = DOC / "results/baseline_api.json"
    records = json.loads(baseline_path.read_text())
    for record in records:
        name = group(record)
        record.update(
            feature_id=name,
            classification=CLASSES[name],
            decision=decision(name),
            justification="FEATURE_AUDIT.md: decision/cost/validation tables; row "
            + name,
        )
    source = subprocess.check_output(
        ["git", "show", BASELINE + ":python/stericx/__init__.py"], cwd=ROOT, text=True
    )
    exports = next(
        ast.literal_eval(node.value)
        for node in ast.parse(source).body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets)
    )
    python_exports = []
    for name in exports:
        feature = group(
            {"path": "python/stericx/__init__.py", "declaration": "class " + name}
        )
        python_exports.append(
            dict(
                name=name,
                feature_id=feature,
                classification=CLASSES[feature],
                decision=decision(feature),
            )
        )
    cli = {
        "parse": "storage",
        "buried-volume": "storage",
        "predict": "models",
        "fit": "models",
        "evaluate": "models",
        "model inspect": "models",
        "model validate": "models",
        "screen": "models",
        "simulate": "kinetics",
        "descriptors": "volume",
        "search": "library_cli",
        "compare": "library_cli",
        "db build": "library_cli",
    }
    report = dict(
        baseline_commit=BASELINE,
        baseline_api_sha256=hashlib.sha256(baseline_path.read_bytes()).hexdigest(),
        declaration_count=len(records),
        classification_counts=dict(Counter(r["classification"] for r in records)),
        scope=(
            "Lexical frozen declaration inventory, including re-exports/support "
            "types; complete source signatures remain frozen. Not an ABI checker."
        ),
        records=records,
        python_exports=python_exports,
        cli_operations=[
            dict(
                command=command,
                feature_id=name,
                classification=CLASSES[name],
                decision=decision(name),
            )
            for command, name in cli.items()
        ],
        research_assets=(
            "Campaign/study controllers, source datasets, failed experiments "
            "and solver orchestration: D; preserve in place outside "
            "production packages."
        ),
    )
    (DOC / "results/feature_declarations.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        json.dumps(
            {k: report[k] for k in ("declaration_count", "classification_counts")}
        )
    )


if __name__ == "__main__":
    main()

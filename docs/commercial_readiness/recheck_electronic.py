"""Repeat the original 4,126 raw-file checks against freshly extracted rows."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    baseline = root / ".stericx/coordination_electronics/features_v3/requests.jsonl"
    binary = root / "target/release/examples/coordination_features"
    output = args.output.resolve()
    output.mkdir(exist_ok=False)
    payload = baseline.read_bytes()
    process = subprocess.run(
        [str(binary)], input=payload, capture_output=True, check=True
    )
    (output / "native.jsonl").write_bytes(process.stdout)
    (output / "native.stderr").write_bytes(process.stderr)
    requests = [json.loads(line) for line in payload.splitlines()]
    rows = [json.loads(line) for line in process.stdout.splitlines()]
    assert len(rows) == len(requests)
    sources = {baseline, binary, Path(__file__).resolve()}
    audit = []
    for request, result in zip(requests, rows, strict=True):
        source = request.get("electronic")
        if source is None:
            continue
        row = result["Ok"]
        raw = json.loads(source["json"])
        features = row["features"]
        errors = []

        def check(
            key, value, features=features, identity=row["identity"], errors=errors
        ):
            delta = abs(features[key]["value"] - float(value))
            assert delta < 1e-11, (identity, key, delta)
            errors.append(delta)

        energies = np.asarray(raw["orbital energies/eV"])
        occupations = np.asarray(raw["fractional occupation"])
        homo = energies[occupations > 1e-6].max()
        lumo = energies[occupations <= 1e-6].min()
        check("electronic.spatial.HOMO", homo)
        check("electronic.spatial.LUMO", lumo)
        check("electronic.spatial.gap", lumo - homo)
        check(
            "electronic.dipole",
            np.linalg.norm(raw["dipole"]) * 8.4783536198e-30 / (1e-21 / 299792458),
        )
        definition = request["definition"]
        donor = definition.get(
            "donor_index", definition.get("frame", {}).get("donor_index")
        )
        charges = np.asarray(raw["partial charges"])
        check("electronic.donor_charge.gfn2_xtb_atomic", charges[donor])
        job = root / source["provenance"]["source"]
        sources.update([job / "charges", job / "wbo"])
        separate = np.loadtxt(job / "charges")
        charge_error = float(np.max(abs(charges - separate)))
        assert charge_error < 1e-7
        for i, j, value in np.atleast_2d(np.loadtxt(job / "wbo")):
            a, b = sorted([int(i) - 1, int(j) - 1])
            check(f"electronic.bond_order.wiberg.{a}-{b}", value)
        audit.append(
            dict(
                identity=row["identity"],
                comparisons=len(errors),
                maximum_error=max(errors),
                separate_charge_file_maximum_error=charge_error,
                geometry_sha256=row["geometry_sha256"],
            )
        )
    comparisons = sum(row["comparisons"] for row in audit)
    assert len(audit) == 60 and comparisons == 4126
    report = dict(
        successful=True,
        electronic_results=len(audit),
        numerical_comparisons=comparisons,
        scope="Raw xTB arrays/charge/WBO checks against fresh native extraction",
        assumptions="Correct extraction does not establish external method accuracy",
        sources={
            str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(sources)
        },
        native_output_sha256=hashlib.sha256(process.stdout).hexdigest(),
        audit=audit,
    )
    destination = output / "report.json"
    with destination.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(
        json.dumps(dict(results=len(audit), comparisons=comparisons, successful=True))
    )


if __name__ == "__main__":
    main()

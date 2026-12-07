"""Six executable local integration examples using original synthetic inputs."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import stericx
from synthetic_inputs import free_request, metal_request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new local output directory")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    request = free_request()
    options = stericx.DescriptorOptions(donor_index=0, reference_index=1)

    # 1. Single molecule: descriptor failures are independent outcomes.
    molecule = stericx.Molecule.from_xyz_string(request["xyz"])
    single = molecule.descriptors(options)
    sterimol = single.sterimol.require()
    assert sterimol.l > 0 and 0 <= sterimol.b1 <= sterimol.b5

    # 2. File batch: retain an unreadable input between valid paths.
    first = args.output / "synthetic_a.xyz"
    second = args.output / "synthetic_b.xyz"
    first.write_text(request["xyz"])
    second.write_text(request["xyz"].replace("1.50000000", "1.60000000"))
    batch = stericx.calculate_files(
        [first, args.output / "missing.xyz", second], options, threads=2
    )
    assert len(batch) == 3 and batch[1].error is not None
    assert batch[0].error is None and batch[2].error is None

    # 3. Explicit metal-centered geometry. This square is an analytical model.
    metal = stericx.molecular_features([metal_request()], threads=1)[0]["Ok"]
    assert metal["selected_atom_indices"] == [1, 2, 3, 4]
    assert metal["features"]["coordination.number"]["value"] == 4
    for name, feature in metal["features"].items():
        if name.startswith("coordination.distance."):
            assert feature["value"] == 2
        if name.startswith("coordination.angle."):
            assert feature["value"] in [90, 180]

    # 4. Ensemble statistics with supplied weights; no thermodynamic claim.
    ensemble = stericx.Ensemble.from_xyz_string(first.read_text() + second.read_text())
    statistics = ensemble.descriptors(
        options,
        population=stericx.SuppliedWeights(
            (1.0, 3.0), "demonstration weights, not physical conformer populations"
        ),
    )
    values = [row.sterimol.require().l for row in statistics.conformers]
    assert math.isclose(statistics.sterimol_l.mean, sum(values) / 2, abs_tol=1e-12)
    assert math.isclose(
        statistics.sterimol_l.weighted_mean,
        (values[0] + 3 * values[1]) / 4,
        abs_tol=1e-12,
    )

    # 5. Extract a separately computed PBE/STO-3G result. StericX does not run SCF.
    data = Path(__file__).with_name("data")
    electronic = json.loads((data / "ph3_pyscf.json").read_text())
    quantum_request = dict(request)
    quantum_request.update(
        identity=electronic["provenance"]["molecular_identity"],
        xyz=(data / "ph3.xyz").read_text(),
        geometry_provenance="original idealized PH3 fixture; see data/PROVENANCE.json",
        electronic=dict(kind="validated_export", result=electronic),
    )
    quantum = stericx.molecular_features([quantum_request], threads=1)[0]["Ok"]
    orbital = electronic["orbitals"][0]
    occupied = [
        e
        for e, o in zip(orbital["energies"], orbital["occupations"], strict=True)
        if o > 1e-6
    ]
    homo = max(occupied) * 27.211386245981
    assert math.isclose(
        quantum["features"]["electronic.spatial.HOMO"]["value"], homo, abs_tol=1e-12
    )
    assert quantum["features"]["electronic.polarizability_isotropic"]["value"] is None

    # 6. Explicit feature-matrix columns and units; no imputation or model fit.
    second_request = {**request, "xyz": second.read_text(), "identity": "synthetic_b"}
    rows = stericx.molecular_features([request, second_request], threads=2)
    columns = ["steric.L", "steric.B1", "steric.B5", "steric.grid_vbur"]
    matrix = [
        [row["Ok"]["features"][name]["value"] for name in columns] for row in rows
    ]
    units = [rows[0]["Ok"]["features"][name]["unit"] for name in columns]
    assert units == ["angstrom", "angstrom", "angstrom", "percent"]
    assert all(v is not None and math.isfinite(v) for row in matrix for v in row)
    result = dict(
        all_examples_passed=True,
        scientific_scope="Synthetic integration demonstrations; no chemical validation",
        single=single.to_dict(),
        batch=[
            dict(path=r.path, error=r.error.message if r.error else None) for r in batch
        ],
        metal=metal,
        ensemble=statistics.to_dict(),
        electronic=quantum,
        feature_matrix=dict(columns=columns, units=units, values=matrix),
    )
    (args.output / "examples.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    (args.output / "electronic_request.json").write_text(
        json.dumps(quantum_request, indent=2) + "\n"
    )
    print(
        json.dumps(dict(all_examples_passed=True, examples=6, output=str(args.output)))
    )


if __name__ == "__main__":
    main()

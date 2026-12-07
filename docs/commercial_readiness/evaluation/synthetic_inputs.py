"""Construct original synthetic geometry requests; no imported molecular dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

PROVENANCE = (
    "Original synthetic geometric assembly; not a chemically validated structure"
)
CONFIG = dict(
    sphere_radius=3.5,
    density=0.01,
    center_distance=2.28,
    radii_scale=1.17,
    include_hydrogens=False,
)


def xyz(atoms):
    return (
        f"{len(atoms)}\n{PROVENANCE}\n"
        + "\n".join(f"{e} {x:.8f} {y:.8f} {z:.8f}" for e, x, y, z in atoms)
        + "\n"
    )


def free_request(count=4, variant=0):
    if count < 4:
        raise ValueError("synthetic free frame requires at least four atoms")
    atoms = [("P", 0.0, 0.0, 0.0)]
    for i in range(3):
        angle = 2 * math.pi * i / 3
        atoms.append(("C", 1.5 * math.cos(angle), 1.5 * math.sin(angle), -0.6))
    for i in range(count - 4):
        angle = i * 2.399963229728653
        radius = 2 + (i % 9) * 0.4 + variant * 0.03
        atoms.append(
            ("C", radius * math.cos(angle), radius * math.sin(angle), -1 - i * 0.12)
        )
    return dict(
        identity=f"synthetic_free_{count}_{variant}",
        xyz=xyz(atoms),
        geometry_provenance=PROVENANCE,
        definition=dict(
            kind="free_ligand", donor_index=0, neighbors=[1, 2, 3], plane_index=1
        ),
        config=dict(CONFIG),
        certified=None,
        profile_radii=[],
        electronic=None,
    )


def metal_request():
    identity = "synthetic_square_planar_mapping"
    atoms = [
        ("Pd", 0, 0, 0),
        ("P", 0, 0, 2),
        ("P", 0, 0, -2),
        ("Cl", 2, 0, 0),
        ("Cl", -2, 0, 0),
    ]
    definition = dict(
        identity=identity,
        metal_index=0,
        metal_element="Pd",
        formal_charge=0,
        multiplicity=1,
        oxidation_state=2,
        electronic_state_provenance="synthetic declaration, no electronic calculation",
        coordination_geometry="hypothetical square planar",
        origin="hypothetical",
        provenance=PROVENANCE,
        ligands=[
            dict(
                identity=f"synthetic_site_{i}",
                instance=f"L{i}",
                role="investigated" if i < 3 else "ancillary",
                atom_indices=[i],
                donor_indices=[i],
            )
            for i in range(1, 5)
        ],
    )
    return dict(
        identity=identity,
        xyz=xyz(atoms),
        geometry_provenance=PROVENANCE,
        definition=dict(
            kind="metal_complex",
            definition=definition,
            selection=dict(kind="all_non_metal"),
            frame=dict(donor_index=1, plane_index=3),
        ),
        config=dict(CONFIG),
        certified=None,
        profile_radii=[],
        electronic=None,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--calculations", type=int, default=100)
    args = parser.parse_args()
    if args.calculations < 0:
        parser.error("calculations must be nonnegative")
    prototypes = [free_request(n) for n in [4, 16, 64, 128]] + [metal_request()]
    lines = [json.dumps(r, separators=(",", ":")).encode() + b"\n" for r in prototypes]
    digest = hashlib.sha256()
    with args.output.open("xb") as stream:
        for i in range(args.calculations):
            data = lines[i % len(lines)]
            stream.write(data)
            digest.update(data)
    manifest = dict(
        source=PROVENANCE,
        calculations=args.calculations,
        distinct_coordinate_strings=min(args.calculations, len(prototypes)),
        note="Repeated synthetic calculations, not unique molecules or customer usage",
        prototype_atom_counts=[4, 16, 64, 128, 5],
        all_settings_in_requests=True,
        sha256=digest.hexdigest(),
        generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    with args.output.with_suffix(".manifest.json").open("x") as stream:
        json.dump(manifest, stream, indent=2)
        stream.write("\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

"""Export numeric columns, units and missingness from benchmark JSONL."""

import argparse
import csv
import json
from pathlib import Path

COLUMNS = {
    "steric.L": "angstrom",
    "steric.B1": "angstrom",
    "steric.B5": "angstrom",
    "steric.grid_vbur": "percent",
    "electronic.spatial.HOMO": "eV",
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--rdkit-demo", action="store_true")
    a = p.parse_args()
    if a.rdkit_demo:
        import numpy as np
        import stericx
        from rdkit import Chem
        from rdkit.Chem import AllChem

        mol = Chem.AddHs(Chem.MolFromSmiles("P(C)(C)C"))
        if AllChem.EmbedMolecule(mol, randomSeed=20261215) != 0:
            raise ValueError("3D embedding failed")
        v = (
            stericx.Molecule.from_rdkit(mol)
            .descriptors(stericx.DescriptorOptions(donor_index=0, reference_index=1))
            .sterimol.require()
        )
        arr = np.asarray([v.l, v.b1, v.b5], dtype=np.float64)
        if not np.isfinite(arr).all():
            raise ValueError("nonfinite values")
        print(arr)
    with a.results.open() as f, a.output.open("x", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            [
                "record_index",
                "status",
                *[f"{k} [{unit}]" for k, unit in COLUMNS.items()],
            ]
        )
        for line in f:
            row = json.loads(line)
            features = (
                row.get("result", {}).get("features", {})
                if row["status"] == "ok"
                else {}
            )
            values = []
            for name, unit in COLUMNS.items():
                feature = features.get(name)
                if feature and feature["unit"] != unit:
                    raise ValueError(f"incompatible unit for {name}")
                values.append(feature["value"] if feature else None)
            writer.writerow([row["record_index"], row["status"], *values])


if __name__ == "__main__":
    main()

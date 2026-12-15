"""Optional untimed one-worker Morfeus/DBSTEP comparison on successful local rows."""

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

for name in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "NUMBA_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from dbstep import sterics  # noqa: E402
from morfeus import BuriedVolume  # noqa: E402
from morfeus.geometry import Sphere  # noqa: E402

VDW = dict(
    H=1.20,
    B=1.92,
    C=1.70,
    N=1.55,
    O=1.52,
    F=1.47,
    Si=2.10,
    P=1.80,
    S=1.80,
    Cl=1.75,
    Br=1.85,
    I=1.98,
)


def compare(q, r):
    c = r["config"]
    d = r["definition"]
    atoms = [s.split() for s in q["xyz"].splitlines()[2:] if s.strip()]
    if any(len(a) != 4 for a in atoms) or len(atoms) != int(q["xyz"].splitlines()[0]):
        raise ValueError("reference requires one simple XYZ")
    coords = np.array([a[1:] for a in atoms], dtype=np.float32).astype(float)
    axes = np.array(r["axes"])
    if d["kind"] == "metal_complex":
        center = coords[d["definition"]["metal_index"]]
    elif d["kind"] == "free_ligand":
        center = coords[d["donor_index"]] + axes[2] * c["center_distance"]
    else:
        raise ValueError("unknown center")
    keep = [
        i
        for i in r["selected_atom_indices"]
        if c["include_hydrogens"] or atoms[i][0] != "H"
    ]
    elements = [atoms[i][0] for i in keep]
    radii = (
        np.array([VDW[e] for e in elements], dtype=np.float32)
        * np.float32(c["radii_scale"])
    ).astype(float)
    if not keep:
        raise ValueError("no selected atoms")
    aligned = (coords[keep] - center) @ axes.T
    radius = c["sphere_radius"]
    density = c["density"]
    if 8 * radius**3 / density > 1000000 or len(keep) > 1024:
        raise ValueError("outside independent comparison budget")
    # A zero-radius dummy marks the origin. H selection has already been applied.
    bv = BuriedVolume(
        ["H", *elements],
        np.vstack([np.zeros(3), aligned]),
        1,
        include_hs=True,
        radii=np.r_[0.0, radii],
        radius=radius,
        density=density,
    )
    nodes = Sphere(
        np.zeros(3), radius, method="projection", density=density, filled=True
    ).points
    hit, _, _ = sterics.occupied(
        nodes,
        aligned,
        radii,
        np.zeros(3),
        SimpleNamespace(grid=1.0, verbose=False, debug=False),
    )
    native = r["features"]["steric.grid_vbur"]["value"]
    return dict(
        native=native,
        morfeus=100 * float(bv.fraction_buried_volume),
        dbstep=100 * len(hit) / len(nodes),
        nodes=len(nodes),
        selected=len(keep),
    )


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("benchmark", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--tolerance-pp", type=float, required=True)
    a = p.parse_args()
    report = json.loads((a.benchmark / "report.json").read_text())
    source = a.benchmark / "results.jsonl"
    if not (
        math.isfinite(a.tolerance_pp)
        and a.tolerance_pp >= 0
        and report["complete"]
        and report["settings"]["threads"] == 1
        and digest(a.input) == report["input_sha256"]
        and digest(source) == report["output_sha256"]
    ):
        p.error("require finite tolerance and an intact one-thread benchmark")
    counts = Counter()
    with a.input.open("rb") as f, source.open("rb") as g, a.out.open("x") as out:
        for index, line in enumerate(g, 1):
            data = f.readline(report["settings"]["record_bytes"] + 1)
            if not data:
                raise ValueError("input ended before results")
            if len(data) > report["settings"]["record_bytes"]:
                while data and not data.endswith(b"\n"):
                    data = f.readline(65536)
            row = json.loads(line)
            if row["record_index"] != index:
                raise ValueError("misordered output")
            result = dict(record=index, status="no_successful_input")
            if row["status"] == "ok":
                try:
                    observed = compare(json.loads(data), row["result"])
                    delta = max(
                        abs(observed[k] - observed["native"])
                        for k in ("morfeus", "dbstep")
                    )
                    result.update(
                        values=observed,
                        max_delta_pp=delta,
                        status="pass" if delta <= a.tolerance_pp else "disagreement",
                    )
                except (ValueError, KeyError, IndexError) as e:
                    result.update(status="unsupported_reference", reason=str(e))
            counts[result["status"]] += 1
            out.write(json.dumps(result, allow_nan=False) + "\n")
        if f.read(1):
            raise ValueError("missing results")
        summary = dict(
            counts=counts,
            tolerance_pp=a.tolerance_pp,
            threads=1,
            input_sha256=report["input_sha256"],
            versions={
                k: importlib.metadata.version(k)
                for k in ["dbstep", "morfeus-ml", "numpy", "scipy"]
            },
        )
        out.write(json.dumps(dict(summary=summary)) + "\n")
    print(json.dumps(summary))
    return 0 if counts["pass"] and counts["pass"] == report["rows"] else 3


if __name__ == "__main__":
    raise SystemExit(main())

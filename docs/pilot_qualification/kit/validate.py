"""Standalone synthetic scientific acceptance checks. Run with the installed wheel."""

import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import stericx
import synthetic_inputs
from synthetic_inputs import free_request, metal_request, xyz

HERE = Path(synthetic_inputs.__file__).resolve().parent


def raw(q):
    return stericx.molecular_features([q], threads=1)[0]


def values(q):
    return {k: v["value"] for k, v in raw(q)["Ok"]["features"].items()}


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def axis():
    m = stericx.Molecule.from_xyz_string(xyz([("C", 0, 0, 0), ("C", 0, 0, 1.5)]))
    v = m.descriptors(
        stericx.DescriptorOptions(donor_index=0, reference_index=1)
    ).sterimol.require()
    observed = [v.l, v.b1, v.b5]
    check(
        all(abs(a - b) < 1e-6 for a, b in zip(observed, [3.2, 1.7, 1.7], strict=True)),
        observed,
    )
    return observed


def angular():
    a = math.radians(0.5)
    x, y = 3 * math.cos(a), 3 * math.sin(a)
    atoms = [("P", 0, 0, -1.5), ("C", 0, 0, 0), ("C", x, y, 0), ("C", -x, -y, 0)]
    molecule = stericx.Molecule.from_xyz_string(xyz(atoms))
    opts = stericx.DescriptorOptions(donor_index=0, reference_index=1)
    b = molecule.descriptors(opts).sterimol.require().b1
    # Opposed carbon centers have zero transverse projection along a perpendicular.
    check(abs(b - (1.7 + 3 * math.sin(a))) < 2e-6, b)
    return dict(continuous=1.7, sampled=b)


def motions():
    q = metal_request()
    a = values(q)
    transformed = []
    for line in q["xyz"].splitlines()[2:]:
        e, x, y, z = line.split()
        transformed.append((e, float(z) + 4, float(x) - 2, float(y) + 8))
    b = values(dict(q, xyz=xyz(transformed)))
    check(a == b, "metal frame did not co-rotate")
    q = free_request()
    before = values(q)
    lines = q["xyz"].splitlines(keepends=True)
    lines[3], lines[4] = lines[4], lines[3]
    q["xyz"] = "".join(lines)
    q["definition"].update(neighbors=[2, 1, 3], plane_index=2)
    after = values(q)
    check(before == after, "atom permutation changed feature values")
    check(a["coordination.number"] == 4 and a["coordination.square_planar_rms"] == 0, a)
    return dict(metal_features=len(a), permuted_features=len(before))


def bounds():
    details = []
    for q, filled in [(metal_request(), True), (free_request(), False)]:
        q.update(
            certified=dict(absolute_tolerance=1e-5, max_cells=16384),
            profile_radii=[0.05, 0.05],
        )
        row = raw(q)["Ok"]
        profile = row["radius_profile"]["entries"]
        check(profile[1]["reused_from_index"] == 0, "duplicate radius")
        # Pd fixture's P sphere covers this entire ball. Free P sphere misses it.
        v = 4 * math.pi * 0.05**3 / 3 if filled else 0.0
        r = profile[0]["result"]
        for key, n in [("total", 1), ("quadrants", 4), ("octants", 8)]:
            regions = [r[key]] if n == 1 else r[key]
            check(len(regions) == n, key)
            for part in regions:
                check(
                    part["lower_bound_angstrom3"]
                    <= v / n
                    <= part["upper_bound_angstrom3"],
                    part,
                )
                check(
                    part["target_met"]
                    == (part["absolute_error_bound_angstrom3"] <= 1e-5),
                    part,
                )
        check(r["target_met"], r["status"])
        details.append(dict(analytical=v, total=r["total"]))
    return details


def exhausted():
    q = free_request()
    q["certified"] = dict(absolute_tolerance=1e-8, max_cells=4)
    r = raw(q)["Ok"]["certified"]
    check(not r["target_met"] and r["status"] == "cell_budget_exhausted", r["status"])
    t = r["total"]
    check(
        t["lower_bound_angstrom3"]
        <= t["volume_angstrom3"]
        <= t["upper_bound_angstrom3"]
        and t["absolute_error_bound_angstrom3"] > 1e-8,
        t,
    )
    return t


def conventions():
    q = free_request()
    q["xyz"] = q["xyz"].replace("4\n", "5\n", 1) + "H 0 0 2.8\n"

    def measure(**kw):
        return values(dict(q, config=dict(q["config"], **kw)))["steric.grid_vbur"]

    v = [
        measure(),
        measure(include_hydrogens=True),
        measure(radii_scale=1.0),
        measure(center_distance=2.1),
    ]
    check(v[1] > v[0] > v[2] and v[3] != v[0], v)
    m = metal_request()
    m["xyz"] = m["xyz"].replace("-2.00000000\n", "-5.00000000\n", 1)
    length = values(m)["steric.L"]
    check(abs(length - 3.8) < 1e-6, length)
    return dict(
        grid_default_H_scale_distance=v, directional_L=length, absolute_axis_L=6.8
    )


def reject():
    q = free_request()
    flat = dict(q, xyz=q["xyz"].replace("-0.60000000", "0.00000000"))
    cases = [
        flat,
        dict(q, xyz="1\nbad\nC NaN 0 0\n"),
        dict(q, config=dict(q["config"], density=1e-35)),
    ]
    errors = [raw(c)["Err"] for c in cases]
    bad = dict(q, electronic={"kind": "orca_console", "result": "unparsed"})
    try:
        raw(bad)
    except stericx.InputError as exc:
        return [*errors, str(exc)]
    raise ValueError("unsupported format was accepted")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    out = p.parse_args().output
    out.mkdir(parents=True)
    if not __debug__:
        raise SystemExit("Run without Python optimization flags")
    rows = []

    def case(name, category, fn):
        try:
            rows.append(dict(name=name, category=category, passed=True, observed=fn()))
        except Exception as error:
            rows.append(
                dict(
                    name=name,
                    category="defect_investigation",
                    expected=category,
                    passed=False,
                    detail=repr(error),
                )
            )

    def example():
        subprocess.run(
            [sys.executable, str(HERE / "examples.py"), str(out / "examples")],
            check=True,
        )
        q = json.loads((out / "examples/electronic_request.json").read_text())
        v = values(q)["electronic.spatial.HOMO"]
        check(
            "Err" in raw(dict(q, xyz=q["xyz"] + "\n")),
            "accepted mismatched electronic hash",
        )
        return dict(independently_checked_homo_eV=v, wrong_hash_rejected=True)

    def malformed():
        subprocess.run(
            [sys.executable, str(HERE / "validate_evaluation.py"), str(out / "errors")],
            check=True,
        )
        return "nine ordered recovery and error workflows passed"

    for name, category, fn in [
        ("axial support", "validated", axis),
        ("half-degree B1 phase", "convention_difference", angular),
        ("mapped rigid motion and order", "validated", motions),
        ("26 analytical integrals", "validated", bounds),
        ("work budget", "unmet_precision", exhausted),
        ("H, radii, distance, directional L", "convention_difference", conventions),
        ("ambiguous frame, NaN, grid overflow, ORCA", "unsupported_input", reject),
        ("ensemble, batch and electronic reference", "validated", example),
        ("bad records", "expected_rejection", malformed),
    ]:
        case(name, category, fn)
    report = dict(
        stericx=stericx.__version__,
        native_sha256=hashlib.sha256(
            Path(stericx._native.__file__).read_bytes()
        ).hexdigest(),
        passed=all(r["passed"] for r in rows),
        cases=rows,
    )
    (out / "validation.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps([r for r in rows if not r["passed"]]))
    return int(not report["passed"])


if __name__ == "__main__":
    raise SystemExit(main())

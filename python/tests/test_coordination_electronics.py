"""Independent equations check native output and Python serialization boundaries."""

import json
from pathlib import Path

import numpy as np
import pytest
import stericx

ROOT = Path(__file__).resolve().parents[2]


def request():
    return json.loads(
        (ROOT / "tests/data/electronic/phosphine_request.json").read_text()
    )


def test_native_electronics_against_independent_array_parse():
    r = request()
    native = json.loads(r["electronic"]["json"])
    row = stericx.molecular_features([r], threads=1)[0]["Ok"]
    energies = np.asarray(native["orbital energies/eV"])
    occupations = np.asarray(native["fractional occupation"])
    h = float(energies[occupations > 1e-6].max())
    lumo = float(energies[occupations <= 1e-6].min())
    f = row["features"]
    assert f["electronic.spatial.HOMO"]["value"] == h
    assert f["electronic.spatial.LUMO"]["value"] == lumo
    assert f["electronic.spatial.gap"]["value"] == pytest.approx(lumo - h, abs=1e-13)
    assert f["electronic.dipole"]["value"] == pytest.approx(
        np.linalg.norm(native["dipole"]) * 8.4783536198e-30 / (1e-21 / 299792458),
        rel=1e-14,
    )
    for i, q in enumerate(native["partial charges"]):
        assert f[f"electronic.charge.gfn2_xtb_atomic.atom{i}"]["value"] == q
    for line in r["electronic"]["wbo"].splitlines():
        if not line.strip():
            continue
        a, b, value = line.split()
        i, j = sorted([int(a) - 1, int(b) - 1])
        assert f[f"electronic.bond_order.wiberg.{i}-{j}"]["value"] == float(value)
    assert (
        "polarizability" not in native
        or f["electronic.polarizability_isotropic"]["value"] is None
    )
    assert stericx.molecular_features([r, r], threads=2) == [{"Ok": row}, {"Ok": row}]


def test_domain_against_numpy_and_deduplicated_training():
    if not hasattr(stericx._native, "assess_feature_domain"):
        with pytest.raises(NotImplementedError, match="research build"):
            stericx.assess_feature_domain(["a"], [], [])
        return
    x = np.array([[0.0, 1.0, 2.0], [1.0, 2.0, 2.0], [3.0, 4.0, 2.0], [4.0, 3.0, 2.0]])
    train = [
        dict(identity=str(i), family="known", values=row.tolist())
        for i, row in enumerate(x)
    ]
    candidate = dict(identity="new", family="new", values=[9.0, -2.0, 3.0])
    output = stericx.assess_feature_domain(["a", "b", "c"], train + train, [candidate])
    model = output["training_domain"]
    a = output["assessments"][0]["Ok"]
    mean = x.mean(0)
    scale = x.std(0)
    scale[scale == 0] = 1.0
    z = (x - mean) / scale
    q = (np.asarray(candidate["values"]) - mean) / scale
    inverse = np.linalg.inv(0.9 * np.cov(z, rowvar=False) + 0.1 * np.eye(3))
    assert np.asarray(model["means"]) == pytest.approx(mean, abs=1e-14)
    assert np.asarray(model["covariance_inverse"]) == pytest.approx(inverse, abs=1e-12)
    assert a["mahalanobis_distance"] == pytest.approx(
        np.sqrt(q @ inverse @ q), rel=1e-13
    )
    assert a["nearest_standardized_distance"] == pytest.approx(
        np.linalg.norm(z - q, axis=1).min(), rel=1e-13
    )
    assert len(model["identities"]) == 4 and a["novel_family"]


def test_integrated_ensemble_missing_values_and_method_rejection():
    r = request()
    result = stericx.molecular_feature_ensemble(
        [r, r],
        correspondence="same actual geometry duplicated for serialization witness",
    )
    assert result["statistics"]["electronic.polarizability_isotropic"]["mean"] is None
    assert result["statistics"]["steric.L"]["standard_deviation"] == 0.0
    bad = request()
    bad["electronic"]["provenance"]["method"] = "unknown"
    with pytest.raises(stericx.CalculationError):
        stericx.molecular_feature_ensemble(
            [r, bad], correspondence="deliberate method mismatch"
        )

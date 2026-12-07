"""Locked subset analysis of the original electronic panel; research only."""

from __future__ import annotations

import ast
import hashlib
import itertools
import json
import os
import platform
import subprocess
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import scipy
import sklearn
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/commercial_readiness"
SOURCE = ROOT / ".stericx/coordination_electronics/models_v1"
OUTPUT = ROOT / ".stericx/commercial_readiness/electronic_ablation_v1"
ALPHAS = [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]
COLUMNS = [
    "electronic.spatial.HOMO",
    "electronic.spatial.LUMO",
    "electronic.donor_charge.gfn2_xtb_atomic",
]
SHORT = ["HOMO", "LUMO", "charge"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def metrics(y, prediction):
    residual = prediction - y
    sst = float(np.sum((y - np.mean(y)) ** 2))
    return dict(
        n=len(y),
        mae=float(np.mean(abs(residual))),
        rmse=float(np.sqrt(np.mean(residual**2))),
        r2=float(1 - np.sum(residual**2) / sst) if sst else None,
        bias=float(np.mean(residual)),
    )


def fit(x, y, groups, fixed_alpha=None):
    scores = []
    if fixed_alpha is None:
        for alpha in ALPHAS:
            losses = []
            for group in sorted(set(groups)):
                test = groups == group
                train = ~test
                if not train.any():
                    continue
                model = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
                model.fit(x[train], y[train])
                losses.append(float(np.mean(abs(model.predict(x[test]) - y[test]))))
            if not losses:
                raise ValueError("fewer than two inner groups")
            scores.append((float(np.mean(losses)), alpha))
        chosen = min(scores)[1]
    else:
        chosen = fixed_alpha
    model = make_pipeline(StandardScaler(), Ridge(alpha=chosen))
    model.fit(x, y)
    return model, chosen, [dict(alpha=a, macro_family_mae=s) for s, a in scores]


def evaluate(observations, panel, *, covariate=True, fixed_alpha=None):
    y = np.array([r["ln_rate"] for r in observations])
    x = np.array(
        [
            ([r["covariate"]] if covariate else []) + panel[r["ligand"]]
            for r in observations
        ]
    )
    groups = np.array([r["family"] for r in observations])
    predicted = np.full(len(y), np.nan)
    folds = []
    for group in sorted(set(groups)):
        test, train = groups == group, groups != group
        train_ligands = sorted(
            {r["ligand"] for r, keep in zip(observations, train, strict=True) if keep}
        )
        test_ligands = sorted(
            {r["ligand"] for r, keep in zip(observations, test, strict=True) if keep}
        )
        assert not set(train_ligands) & set(test_ligands)
        model, alpha, tuning = fit(x[train], y[train], groups[train], fixed_alpha)
        predicted[test] = model.predict(x[test])
        design = model[0].transform(x[train])
        singular = np.linalg.svd(design, compute_uv=False)
        # This describes fitted linear capacity, not chemical generalization.
        df = 1 + np.sum(singular**2 / (singular**2 + alpha))
        folds.append(
            dict(
                fold=str(group),
                train_ligands=train_ligands,
                test_ligands=test_ligands,
                training_observation_ids=[
                    r["observation_id"]
                    for r, keep in zip(observations, train, strict=True)
                    if keep
                ],
                test_observation_ids=[
                    r["observation_id"]
                    for r, keep in zip(observations, test, strict=True)
                    if keep
                ],
                alpha=alpha,
                inner_scores=tuning,
                means=model[0].mean_.tolist(),
                scales=model[0].scale_.tolist(),
                standardized_coefficients=model[1].coef_.tolist(),
                intercept=float(model[1].intercept_),
                effective_degrees_of_freedom=float(df),
                test_metrics=metrics(y[test], predicted[test]),
            )
        )
    if not np.isfinite(predicted).all():
        raise ValueError("Incomplete/nonfinite prediction coverage")
    return dict(
        metrics=metrics(y, predicted),
        predictions=predicted.tolist(),
        folds=folds,
        family_metrics={
            str(g): metrics(y[groups == g], predicted[groups == g])
            for g in sorted(set(groups))
        },
        ligand_metrics={
            name: metrics(
                y[[r["ligand"] == name for r in observations]],
                predicted[[r["ligand"] == name for r in observations]],
            )
            for name in sorted(panel)
            if any(r["ligand"] == name for r in observations)
        },
    )


def main():
    started = time.monotonic()
    OUTPUT.mkdir(exist_ok=False)
    observations = json.loads((SOURCE / "dataset.json").read_text())
    panels = json.loads((SOURCE / "panels.json").read_text())
    historical = json.loads(
        (SOURCE / "primary_family_ridge_predictions.json").read_text()
    )
    prefit = json.loads((SOURCE / "prefit_lock.json").read_text())
    assert sha(SOURCE / "dataset.json") == prefit["data_sha256"]
    assert sha(SOURCE / "panels.json") == prefit["panels_sha256"]
    controller = ROOT / "docs/coordination_electronics/modeling.py"
    declared = next(
        ast.literal_eval(node.value)
        for node in ast.parse(controller.read_text()).body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "ELECTRONIC" for t in node.targets)
    )
    assert declared == COLUMNS
    assert len(observations) == len({r["observation_id"] for r in observations}) == 390
    assert len(panels["D_free"]) == 16
    assert len({r["family"] for r in observations}) == 3
    for r in observations:
        assert len(panels["D_free"][r["ligand"]]) == 3
    subsets = [s for n in [1, 2, 3] for s in itertools.combinations(range(3), n)]
    locked_paths = [
        SOURCE / name
        for name in [
            "dataset.json",
            "panels.json",
            "prefit_lock.json",
            "primary_family_ridge_predictions.json",
        ]
    ]
    locked_paths += [
        controller,
        Path(__file__),
        DOC / "ELECTRONIC_ABLATION_PROTOCOL.md",
    ]
    lock = dict(
        utc=datetime.now(UTC).isoformat(),
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        files={str(p.relative_to(ROOT)): sha(p) for p in locked_paths},
        versions=dict(
            python=platform.python_version(),
            numpy=np.__version__,
            scipy=scipy.__version__,
            sklearn=sklearn.__version__,
        ),
        environment={
            k: os.environ.get(k)
            for k in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]
        },
        columns=COLUMNS,
        alphas=ALPHAS,
        subsets=[list(s) for s in subsets],
        families=dict(Counter(r["family"] for r in observations)),
        reproduction_tolerance=1e-10,
    )
    save(OUTPUT / "prefit_lock.json", lock)
    results = {
        name: evaluate(observations, panels[name])
        for name in ["D_free", "B3_free", "A_covariate"]
    }
    reproduction = {}
    for name, result in results.items():
        old = {r["observation_id"]: r for r in historical if r["panel"] == name}
        assert len(old) == 390
        for row in observations:
            reference = old[row["observation_id"]]
            assert reference["fold"] == row["family"]
            assert reference["observed"] == row["ln_rate"]
        differences = [
            abs(pred - old[row["observation_id"]]["prediction"])
            for row, pred in zip(observations, result["predictions"], strict=True)
        ]
        reproduction[name] = dict(
            max_abs_prediction_difference=max(differences),
            metrics=result["metrics"],
            passed=max(differences) <= 1e-10,
        )
    save(OUTPUT / "reproduction.json", dict(checks=reproduction, results=results))
    assert all(r["passed"] for r in reproduction.values()), (
        "Historical reproduction failed; ablation not run"
    )
    ablations = {}
    for subset in subsets:
        label = "+".join(SHORT[i] for i in subset)
        selected = {n: [v[i] for i in subset] for n, v in panels["D_free"].items()}
        for mode, kwargs in [
            ("primary", {}),
            ("without_covariate", dict(covariate=False)),
            ("fixed_alpha_1", dict(fixed_alpha=1.0)),
        ]:
            ablations[mode + ":" + label] = evaluate(observations, selected, **kwargs)
    deletions = {}
    for name in sorted(panels["D_free"]):
        subset = [r for r in observations if r["ligand"] != name]
        try:
            deletions[name] = evaluate(subset, panels["D_free"])
            deletions[name]["observation_ids"] = [r["observation_id"] for r in subset]
        except Exception as error:
            deletions[name] = dict(failure=repr(error))
    names = sorted(panels["D_free"])
    values = np.array([panels["D_free"][n] for n in names])
    correlation = dict(
        ligands=names,
        values=values.tolist(),
        columns=COLUMNS,
        pearson=np.corrcoef(values, rowvar=False).tolist(),
        spearman=spearmanr(values, axis=0).statistic.tolist(),
        n_independent_ligand_identities=len(names),
    )
    residuals = [
        dict(
            observation_id=r["observation_id"],
            ligand=r["ligand"],
            family=r["family"],
            residual=p - r["ln_rate"],
        )
        for r, p in zip(observations, results["D_free"]["predictions"], strict=True)
    ]
    residuals.sort(key=lambda r: abs(r["residual"]), reverse=True)
    sse = sum(r["residual"] ** 2 for r in residuals)
    influence = dict(
        largest_residuals=residuals[:20],
        sse_fraction_top1=residuals[0]["residual"] ** 2 / sse,
        sse_fraction_top5=sum(r["residual"] ** 2 for r in residuals[:5]) / sse,
    )
    report = dict(
        prefit_lock=lock,
        observations=observations,
        controls=results,
        historical_reproduction=reproduction,
        ablations=ablations,
        ligand_deletions=deletions,
        correlation=correlation,
        influence=influence,
        wall_s=time.monotonic() - started,
        scope=(
            "Exploratory ablation of existing narrow series; "
            "no independent reaction-prediction validation."
        ),
    )
    for path in locked_paths:
        assert sha(path) == lock["files"][str(path.relative_to(ROOT))]
    save(OUTPUT / "results.json", report)
    save(DOC / "results/electronic_ablation.json", report)
    save(DOC / "results/electronic_ablation_prefit.json", lock)
    print(
        json.dumps(
            {
                "historical_reproduction": reproduction,
                "ablations": {k: v["metrics"] for k, v in ablations.items()},
                "deletion_failures": {
                    k: v for k, v in deletions.items() if "failure" in v
                },
            }
        )
    )


if __name__ == "__main__":
    main()

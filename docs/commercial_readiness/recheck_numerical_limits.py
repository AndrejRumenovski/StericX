"""Replay original unmet targets and investigate unchanged regional budgets."""

import copy
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/commercial_readiness"
OUT = ROOT / ".stericx/commercial_readiness/numerical_limits"
BIN = ROOT / ".stericx/commercial_readiness/numerical_observer/release"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(name, engine, requests):
    path = OUT / f"{name}_requests.json"
    path.write_text(json.dumps(requests, indent=2) + "\n")
    raw = OUT / f"{name}_observed.jsonl"
    with raw.open("x") as output, (OUT / f"{name}_resources.txt").open("x") as log:
        subprocess.run(
            ["/usr/bin/time", "-v", str(BIN / engine), str(path)],
            stdout=output,
            stderr=log,
            check=True,
        )
    return list(map(json.loads, raw.read_text().splitlines()))


def main():
    OUT.mkdir(exist_ok=False)
    original = ROOT / "docs/experimental_validation/geometric_subnormal_validation.json"
    region_input = (
        ROOT / ".stericx/experimental_validation/regional_independent_v1/requests.json"
    )
    qs = [r["request"] for r in json.loads(original.read_text())["original_cases"]]
    observed = run("historical_geometric", "geometric", qs)
    failures = []
    for q, r in zip(qs, observed, strict=True):
        lo, hi = q["independent_reference"]
        if (
            q["id"] != r["id"]
            or not r["lower"] <= lo <= hi <= r["upper"]
            or not r["target_met"]
        ):
            failures.append([q["id"], "historical_geometric"])
    regional = [
        q for q in json.loads(region_input.read_text()) if q["id"].startswith("budget_")
    ]
    original_ids = [q["id"] for q in regional]
    base = regional[0]
    for budget in [65536, 262144, 1048576]:
        q = copy.deepcopy(base)
        q.update(id=f"expanded_{budget}", budget=budget)
        regional.append(q)
    for tolerance in [0.05, 0.01, 0.001]:
        q = copy.deepcopy(base)
        q.update(id=f"practical_{tolerance}", budget=262144, tolerance=tolerance)
        regional.append(q)
    rows = run("regional_limits", "regions", regional)
    summary = []
    for q, row in zip(regional, rows, strict=True):
        assert q["id"] == row["id"]
        r = row["result"]
        for key in ["total", "quadrants", "octants"]:
            values = [r[key]] if key == "total" else r[key]
            references = (
                [q["references"][key]] if key == "total" else q["references"][key]
            )
            for v, (lo, hi) in zip(values, references, strict=True):
                if (
                    not v["lower_bound_angstrom3"]
                    <= lo
                    <= hi
                    <= v["upper_bound_angstrom3"]
                ):
                    failures.append([q["id"], key, "enclosure"])
                if v["target_met"] != (
                    v["absolute_error_bound_angstrom3"] <= q["tolerance"]
                ):
                    failures.append([q["id"], key, "status"])
        summary.append(
            dict(
                id=q["id"],
                tolerance=q["tolerance"],
                budget=q["budget"],
                target_met=r["target_met"],
                status=r["status"],
                cells=r["cells_evaluated"],
                total_error=r["total"]["absolute_error_bound_angstrom3"],
                largest_octant_error=max(
                    v["absolute_error_bound_angstrom3"] for v in r["octants"]
                ),
                elapsed_seconds=r["elapsed_seconds"],
            )
        )
    result = dict(
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        historical_geometric_requests=len(qs),
        historical_geometric_targets_met=sum(r["target_met"] for r in observed),
        original_regional_ids=original_ids,
        regional=summary,
        failures=failures,
        hashes={
            str(p.relative_to(ROOT)): sha(p)
            for p in [
                Path(__file__),
                original,
                region_input,
                BIN / "regions",
                BIN / "geometric",
                ROOT / "tests/numerical_assurance.rs",
                ROOT / "tests/fixtures/commercial_sphere_oracle.json",
                *OUT.glob("*.json*"),
            ]
        },
        scope=(
            "Unchanged historical requests plus separately labeled work/tolerance "
            "sensitivities; ordinary-host timing, no performance claim."
        ),
    )
    (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    with (DOC / "results/numerical_limits.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

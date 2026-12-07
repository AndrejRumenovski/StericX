"""Recheck accepted buffering and text-based electronic extraction diagnostics."""

import argparse
import hashlib
import json
import pstats
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = ROOT / ".stericx/commercial_readiness"
    py = base / "envs/production_security/bin/python"
    evaluate = ROOT / "docs/commercial_readiness/evaluation/evaluate.py"
    inputs = base / "industrial_measure_v1/inputs/mixed_100000.jsonl"
    before = json.loads((base / "industrial_measure_v1/summary.json").read_text())
    expected = next(
        r["measurement"]["written_output_sha256"]
        for r in before["runs"]
        if r["kind"] == "evaluation" and r["count"] == 100000
    )
    report = dict(
        complete=False,
        scope="Ordinary-host diagnostics; accepted bounded buffer",
        runs=[],
    )

    def save():
        (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n")

    def run(name, argv):
        with (
            (out / (name + ".stdout")).open("w") as stdout,
            (out / (name + ".stderr")).open("w") as stderr,
        ):
            p = subprocess.run(list(map(str, argv)), stdout=stdout, stderr=stderr)
        row = dict(name=name, argv=list(map(str, argv)), returncode=p.returncode)
        report["runs"].append(row)
        save()
        p.check_returncode()
        row["measurement"] = json.loads((out / (name + ".stdout")).read_text())
        save()
        return row

    for i in range(3):
        row = run(
            f"evaluation_{i}",
            [
                py,
                evaluate,
                inputs,
                out / f"evaluation_{i}",
                "--threads",
                1,
                "--chunk-size",
                128,
            ],
        )
        assert row["measurement"]["written_output_sha256"] == expected
    run(
        "python_profile",
        [
            py,
            "-m",
            "cProfile",
            "-o",
            out / "python.pstats",
            evaluate,
            base / "industrial_measure_v1/inputs/mixed_10000.jsonl",
            out / "profile_data",
            "--threads",
            1,
        ],
    )
    with (out / "python_profile.txt").open("w") as stream:
        pstats.Stats(str(out / "python.pstats"), stream=stream).strip_dirs().sort_stats(
            "cumulative"
        ).print_stats(35)
    # Local historical solver artifacts only; these inputs never enter a bundle.
    requests = {}
    with (
        ROOT / ".stericx/coordination_electronics/features_v3/requests.jsonl"
    ).open() as stream:
        for line in stream:
            value = json.loads(line)
            if (value.get("electronic") or {}).get("kind") == "xtb640":
                requests.setdefault(value["definition"]["kind"], value)
    native = base / "industrial_target/release/examples/coordination_benchmark"
    for kind in ["free_ligand", "metal_complex"]:
        path = out / (kind + ".json")
        path.write_text(json.dumps(requests[kind]))
        for i in range(3):
            row = run(f"xtb_{kind}_{i}", [native, "electronic", path, 100000, 1])
            row["input_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    summaries = {}
    for name in ["evaluation", "xtb_free_ligand", "xtb_metal_complex"]:
        rows = [
            r["measurement"] for r in report["runs"] if r["name"].startswith(name + "_")
        ]
        times = [r["wall_seconds" if name == "evaluation" else "seconds"] for r in rows]
        median = statistics.median(times)
        summaries[name] = dict(
            median_seconds=median,
            min_seconds=min(times),
            max_seconds=max(times),
            mad_seconds=statistics.median(abs(t - median) for t in times),
            calculations=100000,
            calculations_per_second=100000 / median,
        )
    report.update(complete=True, exact_buffered_outputs=True, summaries=summaries)
    save()
    print(json.dumps(summaries))


if __name__ == "__main__":
    main()

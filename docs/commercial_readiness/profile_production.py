"""Collect separate Callgrind instruction profiles and Python call-time evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pstats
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
    native = base / "industrial_target/release/examples/coordination_benchmark"
    python = base / "envs/production_security/bin/python"
    valgrind = Path("/tmp/stericx-commercial-valgrind/usr/bin/valgrind.bin")
    env = dict(
        os.environ, VALGRIND_LIB=str(valgrind.parent.parent / "libexec/valgrind")
    )
    report = dict(
        complete=False,
        scope="Instrumented diagnostics; no CPU-cycle/IPC or native speed claim",
        runs=[],
    )

    def run(name, argv):
        with (
            (out / (name + ".stdout")).open("w") as stdout,
            (out / (name + ".stderr")).open("w") as stderr,
        ):
            result = subprocess.run(
                list(map(str, argv)), stdout=stdout, stderr=stderr, env=env, check=False
            )
        report["runs"].append(
            dict(name=name, argv=list(map(str, argv)), returncode=result.returncode)
        )
        (out / "receipt.json").write_text(json.dumps(report, indent=2) + "\n")
        result.check_returncode()

    for mode, request, iterations in [
        ("geometry", "large", 100),
        ("combined", "electronic", 100),
        ("certified", "free", 10),
        ("aggregation", "electronic", 100),
    ]:
        raw = out / (mode + ".callgrind")
        run(
            mode,
            [
                valgrind,
                "--tool=callgrind",
                "--separate-callers=40",
                f"--callgrind-out-file={raw}",
                native,
                mode,
                base / "industrial_preparation" / (request + ".json"),
                iterations,
                1,
            ],
        )
        run(
            mode + "_flamegraph",
            [
                python,
                ROOT / "docs/ultimate_engine/callgrind_flamegraph.py",
                raw,
                out / (mode + ".svg"),
            ],
        )
    run(
        "python_profile",
        [
            python,
            "-m",
            "cProfile",
            "-o",
            out / "python.pstats",
            ROOT / "docs/commercial_readiness/evaluation/evaluate.py",
            base / "industrial_measure_v1/inputs/mixed_10000.jsonl",
            out / "python_evaluation",
            "--threads",
            1,
            "--chunk-size",
            128,
        ],
    )
    with (out / "python_profile.txt").open("w") as stream:
        pstats.Stats(str(out / "python.pstats"), stream=stream).strip_dirs().sort_stats(
            "cumulative"
        ).print_stats(50)
    report["files"] = {
        p.name: dict(
            bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()
        )
        for p in out.iterdir()
        if p.is_file() and p.name != "receipt.json"
    }
    report["complete"] = True
    (out / "receipt.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

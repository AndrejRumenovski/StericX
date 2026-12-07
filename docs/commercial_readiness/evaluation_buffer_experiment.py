"""Freeze and compare one bounded-output-buffer change; retain every trial."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--baseline",
        type=Path,
        default=Path(__file__).with_name("results") / "buffer_experiment/baseline.py",
    )
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = args.baseline.resolve()
    baseline = out / "baseline.py"
    candidate = out / "candidate.py"
    shutil.copy2(source, baseline)
    text = baseline.read_text()
    old = '(args.output / "results.jsonl").open("xb")'
    assert text.count(old) == 1
    candidate.write_text(
        text.replace(
            old, '(args.output / "results.jsonl").open("xb", buffering=1024 * 1024)'
        )
    )
    base = ROOT / ".stericx/commercial_readiness"
    python = base / "envs/production_security/bin/python"
    inputs = base / "industrial_measure_v1/inputs/mixed_10000.jsonl"
    result = dict(
        complete=False,
        scope=(
            "Alternating ordinary-host diagnostic; one buffering change, "
            "same scientific outputs"
        ),
        files={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [baseline, candidate, inputs]
        },
        trials=[],
    )

    def save():
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")

    for pair in range(4):
        for side in (
            ["baseline", "candidate"] if pair % 2 == 0 else ["candidate", "baseline"]
        ):
            destination = out / f"{side}_{pair}"
            with (
                (out / f"{side}_{pair}.stdout").open("w") as stdout,
                (out / f"{side}_{pair}.stderr").open("w") as stderr,
            ):
                command = [
                    str(python),
                    str(out / (side + ".py")),
                    str(inputs),
                    str(destination),
                    "--threads",
                    "1",
                    "--chunk-size",
                    "128",
                ]
                subprocess.run(
                    command,
                    stdout=stdout,
                    stderr=stderr,
                    env=dict(os.environ, OPENBLAS_NUM_THREADS="1"),
                    check=True,
                )
            report = json.loads((destination / "report.json").read_text())
            result["trials"].append(
                dict(side=side, pair=pair, command=command, report=report)
            )
            save()
    assert len({r["report"]["written_output_sha256"] for r in result["trials"]}) == 1
    result["exact_outputs"] = True
    result["summaries"] = {}
    for side in ["baseline", "candidate"]:
        rows = [r["report"] for r in result["trials"] if r["side"] == side]
        times = [r["wall_seconds"] for r in rows]
        median = statistics.median(times)
        result["summaries"][side] = dict(
            median_seconds=median,
            min_seconds=min(times),
            max_seconds=max(times),
            mad_seconds=statistics.median(abs(t - median) for t in times),
            median_peak_rss_bytes=statistics.median(r["peak_rss_bytes"] for r in rows),
            median_serialization_write_seconds=statistics.median(
                r["serialization_and_write_wall_seconds"] for r in rows
            ),
        )
    result["complete"] = True
    save()
    print(json.dumps(result["summaries"]))


if __name__ == "__main__":
    main()

"""Sequential diagnostic industrial workloads; no customer data or network access.

The historical quiet gate is observed, never relaxed. These measurements remain
diagnostics; a failed gate cannot produce a new controlled competitor claim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs/ultimate_engine"))
from host_activity import measure, postflight  # noqa: E402


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while data := stream.read(1048576):
            h.update(data)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = ROOT / ".stericx/commercial_readiness"
    python = base / "envs/production_security/bin/python"
    native = base / "industrial_target/release/examples/coordination_benchmark"
    allocated = (
        base / "industrial_allocation_target/release/examples/coordination_benchmark"
    )
    evaluation = ROOT / "docs/commercial_readiness/evaluation"
    prepared = base / "industrial_preparation"
    inputs = out / "inputs"
    shutil.copytree(prepared, inputs)
    receipt = dict(
        complete=False,
        scope=(
            "Sequential exploratory measurements; "
            "not a controlled competitor or customer benchmark"
        ),
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        platform=platform.platform(),
        cpu_info=Path("/proc/cpuinfo").read_text(),
        cpu_affinity=sorted(os.sched_getaffinity(0)),
        files={
            str(p): digest(p)
            for p in [
                native,
                allocated,
                Path(__file__),
                evaluation / "evaluate.py",
                evaluation / "synthetic_inputs.py",
            ]
        },
        runs=[],
        summaries=[],
    )

    def save():
        (out / "summary.json").write_text(json.dumps(receipt, indent=2) + "\n")

    def run(name, command, kind, **labels):
        folder = out / name
        folder.mkdir()
        start = time.perf_counter()
        with (
            (folder / "stdout.txt").open("wb") as stdout,
            (folder / "stderr.txt").open("wb") as stderr,
        ):
            status = subprocess.run(
                [
                    "/usr/bin/time",
                    "-f",
                    "%e %U %S %M",
                    "-o",
                    str(folder / "resource.txt"),
                    *map(str, command),
                ],
                stdout=stdout,
                stderr=stderr,
                check=False,
                env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"),
            )
        row = dict(
            name=name,
            kind=kind,
            command=list(map(str, command)),
            returncode=status.returncode,
            outer_wall_seconds=time.perf_counter() - start,
            **labels,
        )
        fields = (folder / "resource.txt").read_text().splitlines()[-1].split()
        row["resources"] = dict(
            wall_seconds=float(fields[0]),
            user_seconds=float(fields[1]),
            system_seconds=float(fields[2]),
            peak_rss_bytes=int(fields[3]) * 1024,
        )
        if status.returncode == 0 and kind in {"native", "allocations", "evaluation"}:
            row["measurement"] = json.loads((folder / "stdout.txt").read_text())
        receipt["runs"].append(row)
        save()
        status.check_returncode()
        print(name, flush=True)
        return row

    for count in [100, 1000, 10000, 100000]:
        run(
            f"generate_{count}",
            [
                python,
                evaluation / "synthetic_inputs.py",
                inputs / f"mixed_{count}.jsonl",
                "--calculations",
                count,
            ],
            "setup",
        )
    receipt["host_preflight"] = measure()
    save()
    # Whole processes include import/startup; internal reports exclude import.
    for count, threads in [
        (100, 1),
        (1000, 1),
        (10000, 1),
        (100000, 1),
        (10000, 2),
        (10000, 6),
    ]:
        for repeat in range(3):
            name = f"evaluation_{count}_t{threads}_r{repeat}"
            run(
                name,
                [
                    python,
                    evaluation / "evaluate.py",
                    inputs / f"mixed_{count}.jsonl",
                    out / (name + "_data"),
                    "--threads",
                    threads,
                    "--chunk-size",
                    128,
                ],
                "evaluation",
                count=count,
                threads=threads,
                repeat=repeat,
            )
    # One million calculations of one original synthetic geometry, not molecules.
    cases = [
        ("xyz", "large", 100000, 1),
        ("electronic", "electronic", 100000, 1),
        ("geometry", "free", 10000, 1),
        ("geometry", "large", 10000, 1),
        ("combined", "electronic", 10000, 1),
        ("combined", "metal", 10000, 1),
        ("aggregation", "electronic", 100000, 1),
        ("certified", "free", 100, 1),
    ]
    cases += [("batch", "free", 31250, t) for t in [1, 2, 6]]
    for mode, request, count, threads in cases:
        for repeat in range(3):
            run(
                f"native_{mode}_{request}_t{threads}_r{repeat}",
                [native, mode, inputs / (request + ".json"), count, threads],
                "native",
                mode=mode,
                request=request,
                iterations=count,
                threads=threads,
                repeat=repeat,
            )
    receipt["host_postflight"] = postflight(out)
    # Instrumentation is deliberately separate from all native timing samples.
    for mode, request, count, threads in cases[:8]:
        run(
            f"allocated_{mode}_{request}",
            [allocated, mode, inputs / (request + ".json"), min(count, 1000), threads],
            "allocations",
            mode=mode,
            request=request,
            threads=threads,
        )
    for kind in ["native", "evaluation"]:
        groups = {}
        for row in receipt["runs"]:
            if row["kind"] == kind:
                key = tuple(
                    (k, row[k])
                    for k in ["mode", "request", "count", "threads"]
                    if k in row
                )
                groups.setdefault(key, []).append(row)
        for key, rows in groups.items():
            seconds = [
                r["measurement"]["seconds" if kind == "native" else "wall_seconds"]
                for r in rows
            ]
            median = statistics.median(seconds)
            counts = [
                r["measurement"][
                    "calculations" if kind == "native" else "records_written"
                ]
                for r in rows
            ]
            assert len(set(counts)) == 1
            if kind == "evaluation":
                assert (
                    len({r["measurement"]["written_output_sha256"] for r in rows}) == 1
                )
            receipt["summaries"].append(
                dict(
                    kind=kind,
                    **dict(key),
                    repeats=len(rows),
                    calculations=counts[0],
                    median_seconds=median,
                    mad_seconds=statistics.median(abs(v - median) for v in seconds),
                    min_seconds=min(seconds),
                    max_seconds=max(seconds),
                    calculations_per_second=counts[0] / median,
                    median_peak_rss_bytes=statistics.median(
                        r["resources"]["peak_rss_bytes"] for r in rows
                    ),
                )
            )
    # The same ordered full feature rows must survive every thread setting.
    assert (
        len(
            {
                r["measurement"]["written_output_sha256"]
                for r in receipt["runs"]
                if r["kind"] == "evaluation" and r["count"] == 10000
            }
        )
        == 1
    )
    receipt["thread_outputs_exact"] = True
    receipt["complete"] = True
    save()


if __name__ == "__main__":
    main()

"""Local radius-profile, flexible-ensemble and interrupted-stream checks."""

from __future__ import annotations

import argparse
import hashlib
import json
import signal
import subprocess
import sys
import time
from pathlib import Path

import stericx
from synthetic_inputs import free_request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    results = {}
    request = free_request()
    request["certified"] = dict(absolute_tolerance=0.5, max_cells=12000)
    request["profile_radii"] = [2.0, 3.0, 3.5, 4.0, 5.0, 3.5]
    start = time.perf_counter()
    rows = stericx.molecular_features([request] * 100, threads=2)
    assert all("Ok" in row for row in rows)

    # Timing instrumentation varies; all scientific fields remain exact.
    def scientific(value):
        if isinstance(value, dict):
            return {
                k: scientific(v)
                for k, v in value.items()
                if k not in {"elapsed_seconds", "preparation_seconds"}
            }
        if isinstance(value, list):
            return [scientific(v) for v in value]
        return value

    assert all(scientific(row) == scientific(rows[0]) for row in rows)
    result = rows[0]["Ok"]
    profile = result["radius_profile"]
    assert len(profile["entries"]) == 6
    results["radius_profile"] = dict(
        calculations=100,
        radii_per_request=6,
        unique_radii=5,
        wall_seconds=time.perf_counter() - start,
        result=result,
        identical_scientific_rows=100,
        scientific_sha256=hashlib.sha256(
            json.dumps(scientific(rows[0]), sort_keys=True).encode()
        ).hexdigest(),
    )
    # Original geometric variations, not a sampled thermodynamic ensemble.
    geometries = [free_request(16, i)["xyz"] for i in range(1000)]
    start = time.perf_counter()
    ensemble = stericx.Ensemble.from_xyz_string("".join(geometries))
    summary = ensemble.descriptors(
        stericx.DescriptorOptions(donor_index=0, reference_index=1)
    )
    assert len(summary.conformers) == 1000
    values = [row.sterimol.require().l for row in summary.conformers]
    assert abs(sum(values) / len(values) - summary.sterimol_l.mean) < 1e-10
    results["ensemble"] = dict(
        conformers=1000,
        distinct_coordinate_strings=len(set(geometries)),
        wall_seconds=time.perf_counter() - start,
        arithmetic_l_mean=summary.sterimol_l.mean,
        thermodynamic_claim=False,
    )
    # Interrupt only this child. Do not touch unrelated host processes.
    source = out / "long_input.jsonl"
    subprocess.run(
        [
            sys.executable,
            str(here / "synthetic_inputs.py"),
            str(source),
            "--calculations",
            "100000",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    destination = out / "interrupted"
    with (
        (out / "interrupted.stdout").open("wb") as stdout,
        (out / "interrupted.stderr").open("wb") as stderr,
    ):
        process = subprocess.Popen(
            [
                sys.executable,
                str(here / "evaluate.py"),
                str(source),
                str(destination),
                "--threads",
                "1",
            ],
            stdout=stdout,
            stderr=stderr,
        )
        deadline = time.monotonic() + 30
        path = destination / "results.jsonl"
        while process.poll() is None and (
            not path.exists() or path.stat().st_size < 1048576
        ):
            if time.monotonic() > deadline:
                process.kill()
                raise RuntimeError("interruption check did not reach its prefix")
            time.sleep(0.01)
        assert process.poll() is None
        process.send_signal(signal.SIGINT)
        status = process.wait(timeout=30)
    assert status != 0
    lines = path.read_bytes().splitlines()
    parsed = [json.loads(line) for line in lines]
    assert 0 < len(parsed) < 100000
    assert [r["record_index"] for r in parsed] == list(range(1, len(parsed) + 1))
    report = json.loads((destination / "report.json").read_text())
    assert not report["complete"]
    results["interruption"] = dict(
        returncode=status,
        valid_prefix_records=len(parsed),
        report=report,
        limitation=(
            "One cooperative SIGINT check; "
            "no SIGKILL/power-loss or automatic-resume guarantee"
        ),
    )
    (out / "report.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({"checks": list(results), "passed": True}))


if __name__ == "__main__":
    main()

"""Ordinary-host size, source-scope, memory and exact-output diagnostics."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import statistics
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / ".stericx/commercial_readiness"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def modules(depfile, source):
    dependencies = shlex.split(depfile.read_text().splitlines()[0].split(": ", 1)[1])
    paths = sorted(
        {Path(p) for p in dependencies if Path(p).is_relative_to(source / "src")}
    )
    return dict(
        files={
            str(p.relative_to(source)): dict(
                bytes=p.stat().st_size,
                lines=len(p.read_text().splitlines()),
                sha256=sha(p),
            )
            for p in paths
        },
        file_count=len(paths),
        physical_lines=sum(len(p.read_text().splitlines()) for p in paths),
        source_bytes=sum(p.stat().st_size for p in paths),
    )


def main():
    out = LOCAL / "consolidation_diagnostic"
    out.mkdir(exist_ok=False)
    fixtures = [out / "synthetic_a.xyz", out / "synthetic_b.xyz"]
    fixtures[0].write_text(
        "4\nsynthetic A\nP 0 0 0\nC 1.4 0 .45\nC -.7 1.212 .45\nC -.7 -1.212 .45\n"
    )
    fixtures[1].write_text(
        "4\nsynthetic B\nP 0 0 0\nC 1.5 0 .55\nC -.75 1.299 .55\nC -.75 -1.299 .55\n"
    )
    malformed = out / "malformed.xyz"
    malformed.write_text("2\ntruncated\nP 0 0 0\n")
    inputs = fixtures * 500
    inputs.insert(500, malformed)
    binaries = {
        "before": LOCAL / "baseline/stericx_before_consolidation",
        "production": ROOT / "target/release/stericx",
    }
    frozen = json.loads(
        (
            ROOT / "docs/commercial_readiness/results/consolidation_artifacts.json"
        ).read_text()
    )
    for binary in binaries.values():
        assert sha(binary) == frozen[str(binary.relative_to(ROOT))]["sha256"]
    runs = []
    expected = None
    for threads in [1, 6]:
        for repeat in range(5):
            for label in (
                ["before", "production"]
                if repeat % 2 == 0
                else ["production", "before"]
            ):
                prefix = out / f"{threads}_{repeat}_{label}"
                argv = [
                    str(binaries[label]),
                    "descriptors",
                    *map(str, inputs),
                    "--sterimol-axis",
                    "coordination",
                    "--format",
                    "json",
                ]
                environment = dict(
                    os.environ, RAYON_NUM_THREADS=str(threads), LC_ALL="C"
                )
                environment.pop("STERICX_PROFILE_PATH", None)
                start = time.perf_counter()
                with (
                    prefix.with_suffix(".stdout").open("wb") as stdout,
                    prefix.with_suffix(".stderr").open("wb") as stderr,
                ):
                    result = subprocess.run(
                        [
                            "/usr/bin/time",
                            "-f",
                            "%e %U %S %M",
                            "-o",
                            str(prefix.with_suffix(".time")),
                            *argv,
                        ],
                        cwd=ROOT,
                        env=environment,
                        stdout=stdout,
                        stderr=stderr,
                        timeout=120,
                    )
                elapsed = time.perf_counter() - start
                assert result.returncode == 0
                values = list(
                    map(float, prefix.with_suffix(".time").read_text().split())
                )
                hashes = {
                    name: sha(prefix.with_suffix("." + name))
                    for name in ["stdout", "stderr"]
                }
                if expected is None:
                    expected = hashes
                    assert (
                        len(json.loads(prefix.with_suffix(".stdout").read_text()))
                        == 1000
                    )
                    assert "skipped" in prefix.with_suffix(".stderr").read_text()
                assert hashes == expected, (threads, repeat, label)
                runs.append(
                    dict(
                        threads=threads,
                        repeat=repeat,
                        build=label,
                        wall_s=elapsed,
                        child_wall_s=values[0],
                        user_s=values[1],
                        system_s=values[2],
                        peak_rss_kib=int(values[3]),
                        exact=True,
                        hashes=hashes,
                    )
                )
    source = LOCAL / "pre_consolidation_source"
    scope = {
        "before_library": modules(
            source / "python/target/release/lib_native.d", source
        ),
        "production_library": modules(ROOT / "target/release/libsteric_x.d", ROOT),
    }
    summary = {}
    for threads in [1, 6]:
        for label in binaries:
            rows = [r for r in runs if r["threads"] == threads and r["build"] == label]
            wall = [r["wall_s"] for r in rows]
            median = statistics.median(wall)
            summary[f"{label}_{threads}"] = dict(
                wall_median_s=median,
                wall_mad_s=statistics.median(abs(x - median) for x in wall),
                rss_median_kib=statistics.median(r["peak_rss_kib"] for r in rows),
                rss_range_kib=[
                    min(r["peak_rss_kib"] for r in rows),
                    max(r["peak_rss_kib"] for r in rows),
                ],
            )
    report = dict(
        scope=(
            "Ordinary host, no quiet gates, no controlled speed claim; "
            "fresh processes and warmed file cache."
        ),
        input=dict(
            unique_synthetic_geometries=2,
            valid_calculations=1000,
            invalid_records=1,
            files={p.name: sha(p) for p in [*fixtures, malformed]},
            settings=dict(
                axis="coordination",
                sphere_radius=3.5,
                density=0.01,
                center_distance=2.28,
                radii_scale=1.17,
            ),
        ),
        binaries={
            k: dict(path=str(v), sha256=sha(v), bytes=v.stat().st_size)
            for k, v in binaries.items()
        },
        physical_source_scope=scope,
        summary=summary,
        trials=runs,
        caveat=(
            "Physical module lines include comments, tests and cfg blocks. "
            "Not cyclomatic complexity or coverage. No timing outliers removed."
        ),
    )
    with (
        ROOT / "docs/commercial_readiness/results/consolidation_diagnostic.json"
    ).open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()

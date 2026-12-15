"""Bounded diagnostic benchmark and exact replay comparison for local requests."""

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time
from collections import Counter
from contextlib import ExitStack
from itertools import islice
from pathlib import Path

import evaluate
import stericx


def scientific(row):
    if isinstance(row, dict):
        return {
            k: scientific(v)
            for k, v in row.items()
            if k not in ("elapsed_seconds", "preparation_seconds")
        }
    if isinstance(row, list):
        return [scientific(x) for x in row]
    return row


def quantiles(hist):
    # Upper edges of logarithmic microsecond buckets, relative width <=1%.
    out = {}
    n = sum(hist.values())
    seen = 0
    for bucket, count in sorted(hist.items()):
        seen += count
        for percent in [50, 95, 99]:
            if seen >= math.ceil(percent * n / 100):
                out.setdefault(str(percent), 1.01**bucket / 1e6)
    return out


def bounded(record, args):
    index, q, error = record
    if error:
        return record
    try:
        cfg = q["config"]
        r = float(cfg["sphere_radius"])
        d = float(cfg["density"])
        if not (0 < r <= 100 and 1e-12 <= d and 8 * r**3 / d <= args.grid_limit):
            raise ValueError("outside pilot grid budget")
        if not isinstance(q["xyz"], str) or len(q["xyz"].splitlines()) > args.atoms + 2:
            raise ValueError("outside pilot atom budget")
        if not all(
            k in cfg for k in ("center_distance", "include_hydrogens", "radii_scale")
        ):
            raise ValueError("incomplete settings")
        radii = q.get("profile_radii", [])
        opt = q.get("certified")
        if (
            len(radii) > 64
            or (radii and not opt)
            or (
                opt is not None
                and (len(radii) + 1) * int(opt["max_cells"]) > args.cells
            )
        ):
            raise ValueError("outside pilot profile or cell budget")
    except (ValueError, KeyError, OverflowError, TypeError) as exc:
        return index, None, str(exc)
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--threads", type=int, default=1)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--record-bytes", type=int, default=2**20)
    p.add_argument("--atoms", type=int, default=1024)
    p.add_argument("--grid-limit", type=int, default=1000000)
    p.add_argument("--cells", type=int, default=262144)
    p.add_argument("--against", type=Path, help="prior complete benchmark directory")
    a = p.parse_args()
    if (
        min(a.batch, a.record_bytes, a.atoms, a.grid_limit, a.cells, a.threads) <= 0
        or a.threads > len(os.sched_getaffinity(0))
        or a.batch * a.record_bytes > 256 * 2**20
    ):
        p.error(
            "positive limits, available CPUs and at most 256 MiB raw batch required"
        )
    a.output.mkdir(parents=True)
    dig = hashlib.sha256()
    written = hashlib.sha256()
    cpuinfo = Path("/proc/cpuinfo").read_text().splitlines()
    report = dict(
        complete=False,
        kind="diagnostic; no controlled speed claim",
        settings={k: str(v) if isinstance(v, Path) else v for k, v in vars(a).items()},
        stericx=stericx.__version__,
        python=sys.version,
        os=platform.platform(),
        cpu=next(
            (
                s.split(":", 1)[-1].strip()
                for s in cpuinfo
                if s.startswith("model name")
            ),
            None,
        ),
        cpus=sorted(os.sched_getaffinity(0)),
        memory=Path("/proc/meminfo").read_text().splitlines()[0],
        native_sha256=hashlib.sha256(
            Path(stericx._native.__file__).read_bytes()
        ).hexdigest(),
        controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        counts=Counter(),
        rows=0,
        differences=0,
        first_differences=[],
        api_seconds=0,
        batches=0,
    )
    evaluate.write_json(a.output / "started.json", report)
    hist = Counter()
    t = time.perf_counter()
    cpu = time.process_time()
    try:
        with ExitStack() as stack:
            source = stack.enter_context(a.input.open("rb"))
            rows = evaluate.records(source, a.record_bytes, dig)
            out = stack.enter_context(
                (a.output / "results.jsonl").open("xb", buffering=1024**2)
            )
            if a.against:
                baseline = json.loads((a.against / "report.json").read_text())
                if not baseline["complete"]:
                    raise ValueError("incomplete reference")
                previous = stack.enter_context((a.against / "results.jsonl").open("rb"))
                refhash = hashlib.sha256()
            while chunk := list(islice((bounded(r, a) for r in rows), a.batch)):
                start = time.perf_counter()
                calculated = list(evaluate.calculate(chunk, a.threads))
                duration = time.perf_counter() - start
                hist[math.ceil(math.log(max(1.0, duration * 1e6), 1.01))] += 1
                report["api_seconds"] += duration
                report["batches"] += 1
                for row in calculated:
                    if a.against:
                        line = previous.readline()
                        refhash.update(line)
                        if not line or scientific(json.loads(line)) != scientific(row):
                            report["differences"] += 1
                            if len(report["first_differences"]) < 20:
                                report["first_differences"].append(row["record_index"])
                    data = (
                        json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n"
                    ).encode()
                    out.write(data)
                    written.update(data)
                    report["counts"][row["status"]] += 1
                    report["rows"] += 1
                out.flush()
            if a.against and (
                previous.read(1)
                or baseline["input_sha256"] != dig.hexdigest()
                or baseline["output_sha256"] != refhash.hexdigest()
            ):
                raise ValueError("reference size, hash or source mismatch")
        report["complete"] = True
    finally:
        elapsed = time.perf_counter() - t
        report.update(
            wall_seconds=elapsed,
            cpu_seconds=time.process_time() - cpu,
            rows_per_second=report["rows"] / elapsed,
            api_batch_latency_upper_seconds=quantiles(hist),
            peak_rss_bytes=evaluate.peak_rss_bytes(),
            input_sha256=dig.hexdigest(),
            output_sha256=written.hexdigest(),
        )
        evaluate.write_json(a.output / "report.json", report)
    print(json.dumps(report))
    return (
        3
        if report["rows"] == 0
        or report["counts"]["ok"] != report["rows"]
        or report["differences"]
        else 0
    )


if __name__ == "__main__":
    raise SystemExit(main())

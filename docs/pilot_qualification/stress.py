"""Bounded local Linux diagnostics using only the original synthetic examples."""

import argparse
import concurrent.futures
import json
import math
import resource
import subprocess
import sys
import time
from pathlib import Path

import stericx

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "commercial_readiness/evaluation"
sys.path.insert(0, str(EVAL))
from evaluate import current_rss_bytes, peak_rss_bytes  # noqa: E402
from synthetic_inputs import free_request, metal_request  # noqa: E402


def pressure(out):
    data = EVAL / "data"
    source = json.loads((data / "ph3_pyscf.json").read_text())
    source["provenance"]["source"] = "s" * (4 * 1024**2)
    req = dict(
        free_request(),
        identity=source["provenance"]["molecular_identity"],
        xyz=(data / "ph3.xyz").read_text(),
        electronic=dict(kind="validated_export", result=source),
    )
    records = out / "large.jsonl"
    good = json.dumps(req).encode() + b"\n"
    records.write_bytes(good + good[: len(good) // 2] + b"\n" + good)

    def limit():
        resource.setrlimit(resource.RLIMIT_FSIZE, (65536, 65536))

    results = {}
    for mode in ("full", "retry"):
        dst = out / mode
        cmd = [
            sys.executable,
            str(EVAL / "evaluate.py"),
            str(records),
            str(dst),
            "--chunk-size",
            "1",
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            timeout=45,
            preexec_fn=limit if mode == "full" else None,
        )
        (out / (mode + ".stderr")).write_bytes(proc.stderr)
        rep = json.loads((dst / "report.json").read_text())
        if mode == "full":
            assert (
                proc.returncode != 0
                and not rep["complete"]
                and b"File too large" in proc.stderr
            )
        else:
            rows = [
                json.loads(line)
                for line in (dst / "results.jsonl").read_bytes().splitlines()
            ]
            assert proc.returncode == 3 and [r["status"] for r in rows] == [
                "ok",
                "error",
                "ok",
            ], str(rows[0].get("error"))
            assert rows[0]["result"] == rows[2]["result"]
        results[mode] = [
            proc.returncode,
            rep["complete"],
            rep["failed_records"],
            rep["peak_rss_bytes"],
        ]
    return dict(bytes_per_valid=len(good), runs=results)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("--seconds", type=int, default=150)
    args = p.parse_args()
    assert 6 <= args.seconds <= 600
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    args.output.mkdir()
    report = dict(large=pressure(args.output), runs=[])
    mixed = [free_request(n) for n in (4, 16, 64, 128, 512)] + [
        metal_request(),
        dict(free_request(), xyz="1\ninvalid\nP NaN 0 0\n"),
    ]
    inputs = mixed * 8

    def calculate(threads):
        return stericx.molecular_features(inputs, threads=threads)

    expected = calculate(1)
    assert all(("Err" in row) == (i % 7 == 6) for i, row in enumerate(expected))
    for threads, clients in ((1, 1), (2, 1), (4, 1), (1, 4)):
        start = time.monotonic()
        cpu = time.process_time()
        samples = []
        rss = [current_rss_bytes()]
        count = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=clients) as pool:
            while time.monotonic() - start < args.seconds / 4:
                t = time.monotonic()
                futures = [pool.submit(calculate, threads) for _ in range(clients)]
                rows = [f.result(timeout=30) for f in futures]
                samples.append(time.monotonic() - t)
                assert all(result == expected for result in rows)
                count += clients * len(inputs)
                if time.monotonic() - start >= len(rss) * 2:
                    rss.append(current_rss_bytes())
        elapsed = time.monotonic() - start
        cpu = time.process_time() - cpu
        samples.sort()
        rss.append(current_rss_bytes())
        report["runs"].append(
            dict(
                threads=threads,
                clients=clients,
                records=count,
                known_invalid=count // 7,
                unexpected=0,
                wall_s=elapsed,
                cpu_s=cpu,
                mean_busy_cores=cpu / elapsed,
                records_per_s=count / elapsed,
                rounds=len(samples),
                round_ms={
                    str(p): 1000 * samples[math.ceil(p * len(samples) / 100) - 1]
                    for p in [50, 95, 99, 100]
                },
                rss_bytes=rss,
                peak_bytes=peak_rss_bytes(),
                growth_bytes=rss[-1] - rss[0],
            )
        )
        print(json.dumps(report["runs"][-1]), flush=True)
        (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

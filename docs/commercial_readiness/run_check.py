"""Run one reproducible local check, preserving failures and resource receipts."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--cwd", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=float, default=1800)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    argv = args.command
    if argv[:1] == ["--"]:
        argv = argv[1:]
    if not argv or Path(args.name).name != args.name:
        parser.error("provide a simple unique check name and a command")
    output = ROOT / ".stericx/commercial_readiness/checks" / args.name
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    result = dict(command=argv, cwd=str(args.cwd), started_utc=datetime.now(UTC).isoformat(),
                  source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  environment={k: v for k, v in os.environ.items() if k in {
                      "CARGO_TARGET_DIR", "RUSTFLAGS", "RAYON_NUM_THREADS", "OMP_NUM_THREADS",
                      "OPENBLAS_NUM_THREADS", "CARGO_NET_OFFLINE", "PYO3_PYTHON", "PYTHONPATH"}})
    with (output / "stdout.txt").open("w") as stdout, (output / "stderr.txt").open("w") as stderr:
        try:
            process = subprocess.Popen(["/usr/bin/time", "-v", "-o", str(output / "resources.txt"), *argv],
                                       cwd=args.cwd, stdout=stdout, stderr=stderr, start_new_session=True)
            try:
                result["returncode"] = process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                result.update(returncode=None, error="campaign check exceeded its timeout")
        except OSError as error:
            result.update(returncode=None, error=str(error))
    result["wall_seconds"] = time.monotonic() - started
    result["files"] = {p.name: dict(bytes=p.stat().st_size,
                                   sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                       for p in sorted(output.iterdir())}
    receipt = ROOT / "docs/commercial_readiness/results" / (args.name + ".json")
    with receipt.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result))
    raise SystemExit(result["returncode"] if result["returncode"] is not None else 1)


if __name__ == "__main__":
    main()

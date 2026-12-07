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
    result = dict(
        command=argv,
        cwd=str(args.cwd),
        started_utc=datetime.now(UTC).isoformat(),
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        environment={
            k: v
            for k, v in os.environ.items()
            if k
            in {
                "CARGO_TARGET_DIR",
                "RUSTFLAGS",
                "RAYON_NUM_THREADS",
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "CARGO_NET_OFFLINE",
                "PYO3_PYTHON",
                "PYTHONPATH",
                "UV_PROJECT_ENVIRONMENT",
                "RUSTUP_HOME",
                "XDG_CACHE_HOME",
            }
        },
    )
    # Bind checks to working source bytes, not only HEAD (checks often precede
    # their accepted implementation commit). Exclude built extensions/caches.
    source_paths = sorted(
        {
            p
            for base in ("src", "tests", "examples", "python")
            for p in (ROOT / base).rglob("*")
            if p.is_file()
            and p.suffix in {".rs", ".py", ".pyi", ".toml", ".lock"}
            and not any(
                part in {"target", "__pycache__", ".venv"}
                for part in p.relative_to(ROOT).parts
            )
        }
        | {
            ROOT / "Cargo.toml",
            ROOT / "Cargo.lock",
            ROOT / "pyproject.toml",
            ROOT / "uv.lock",
            Path(__file__).resolve(),
        }
    )
    result["source_files"] = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in source_paths
    }
    result["source_manifest_sha256"] = hashlib.sha256(
        json.dumps(result["source_files"], sort_keys=True).encode()
    ).hexdigest()
    result["controller_files"] = {
        str(p): hashlib.sha256(p.read_bytes()).hexdigest()
        for value in argv
        if (p := (args.cwd / value)).is_file() and p.suffix in {".py", ".sh"}
    }
    # Preserve executable controllers even when an uncommitted experiment is
    # subsequently corrected. A hash alone cannot recover those original bytes.
    result["controller_snapshots"] = {}
    for index, source in enumerate(result["controller_files"]):
        path = Path(source)
        name = f"controller_{index:03d}_{path.name}"
        (output / name).write_bytes(path.read_bytes())
        result["controller_snapshots"][source] = name
    # Keep provenance even if execution is interrupted or a controller claims
    # the same final summary filename as the outer check.
    (output / "started.json").write_text(json.dumps(result, indent=2) + "\n")
    with (
        (output / "stdout.txt").open("w") as stdout,
        (output / "stderr.txt").open("w") as stderr,
    ):
        try:
            process = subprocess.Popen(
                ["/usr/bin/time", "-v", "-o", str(output / "resources.txt"), *argv],
                cwd=args.cwd,
                stdout=stdout,
                stderr=stderr,
                start_new_session=True,
            )
            try:
                result["returncode"] = process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
                result.update(
                    returncode=None, error="campaign check exceeded its timeout"
                )
        except OSError as error:
            result.update(returncode=None, error=str(error))
    result["wall_seconds"] = time.monotonic() - started
    result["files"] = {
        p.name: dict(
            bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()
        )
        for p in sorted(output.iterdir())
    }
    receipt = ROOT / "docs/commercial_readiness/results" / (args.name + ".json")
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    with receipt.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in {"source_files", "controller_files"}
            }
        )
    )
    raise SystemExit(result["returncode"] if result["returncode"] is not None else 1)


if __name__ == "__main__":
    main()

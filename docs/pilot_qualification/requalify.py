"""Bounded workstation replay. Reuses the sealed controllers and private fixtures."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OLD = ROOT / "docs/commercial_readiness"
LOCAL = ROOT / ".stericx/pilot"
PRIOR = ROOT / ".stericx/commercial_readiness"
GROUPS = {
    "history": [
        "security_replay_build",
        "security_replay_observe",
        "security_replay_compare",
    ],
    "rust": [
        "final_rust_all_check",
        "final_clippy_check",
        "security_production_cli_build",
        "security_msrv_cli",
        "security_msrv_python",
        "security_python_clippy",
    ],
    "science": [
        "aligned_numerical",
        "electronic_replay_build",
        "electronic_reference_final_check",
        "electronic_portable_replay",
        "competitor_build_check",
        "competitor_preflight_check",
    ],
    "wheels": [
        "security_wheel_build",
        "security_wheel_validation",
        "security_research_wheel_build",
        "security_research_wheel_validation",
    ],
    "security": [
        "cargo_deny_root",
        "cargo_deny_python",
        "isolated_miri_parser_counts",
        "parser_fuzz_patched",
    ],
    "admission": ["competitor_timing_admission_check"],
}


def run(name, command, cwd=ROOT, timeout=900):
    if (
        shutil.disk_usage(ROOT).free
        < int(os.getenv("PILOT_RESERVE_GIB", "252")) * 2**30
    ):
        raise RuntimeError("disk reserve")
    if (
        int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0])
        < 12 * 2**20
    ):
        raise RuntimeError("memory reserve")
    LOCAL.mkdir(exist_ok=True)
    log = LOCAL / (name + ".log")
    start = time.time()
    print("start", name, flush=True)
    env = dict(
        os.environ,
        CARGO_BUILD_JOBS="3",
        RAYON_NUM_THREADS="3",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        RUST_TEST_THREADS="3",
        PYTHONDONTWRITEBYTECODE="1",
    )
    stats = LOCAL / (name + ".time")
    with log.open("xb") as stream:
        status = subprocess.call(
            [
                "/usr/bin/time",
                "-f",
                "%e %U %S %M",
                "-o",
                stats,
                "timeout",
                "-k",
                "10",
                str(timeout),
                *command,
            ],
            stdout=stream,
            stderr=subprocess.STDOUT,
            cwd=cwd,
            env=env,
        )
    receipt = dict(
        name=name,
        started=start,
        command=command,
        cwd=str(Path(cwd).resolve().relative_to(ROOT)),
        status=status,
        seconds_user_system_maxrssKiB=stats.read_text().splitlines()[-1],
        log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    )
    with (LOCAL / (name + ".json")).open("x") as stream:
        json.dump(receipt, stream)
    print(name, status, flush=True)
    return status


def replay(name):
    if name == "aligned_numerical":
        return run(name, [".venv/bin/python", "docs/pilot_qualification/numerical.py"])
    spec = json.loads((OLD / "results" / (name + ".json")).read_text())
    cwd = ROOT if Path(spec["cwd"]).is_absolute() else ROOT / spec["cwd"]
    cmd = spec["command"]
    for i, token in enumerate(cmd):
        for path in (
            "historical_build_security",
            "historical_observations_security",
            "historical_comparison_security",
            "independent_regions",
            "independent_profiles",
            "electronic_reference_final",
            "electronic_portable_replay",
            "competitor_current_build",
            "competitor_preflight_v1",
            "competitor_timing_v1",
        ):
            token = token.replace(
                ".stericx/commercial_readiness/" + path, ".stericx/pilot/" + path
            )
        cmd[i] = token.replace("production_security", "pilot_prod").replace(
            "research_security", "pilot_research"
        )
    if name == "parser_fuzz_patched":
        corpus = LOCAL / "corpus"
        corpus.mkdir()
        cmd[cmd.index(".stericx/commercial_readiness/fuzz_corpus")] = str(corpus)
        cmd[cmd.index("-seed=20261207")] = "-seed=20261215"
    status = run(name, cmd, cwd)
    if name.endswith("wheel_validation") and status == 0:
        (OLD / "results" / (cmd[-1] + "_wheel_validation.json")).rename(
            LOCAL / (cmd[-1] + "_wheel_validation.json")
        )
    return status


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=GROUPS)
    args = p.parse_args()
    for name in GROUPS[args.group]:
        if replay(name):
            raise SystemExit(f"{name} failed, see {LOCAL}")

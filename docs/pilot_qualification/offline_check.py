"""Verify a locally generated archive and exercise clean isolated installations."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from package_local import LOCAL, sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name")
    p.add_argument("run")
    a = p.parse_args()
    if not __debug__:
        raise SystemExit("checks require assertions")
    base = LOCAL / a.name
    evidence = base / a.run
    evidence.mkdir()
    (archive,) = base.glob("*.tar.gz")
    assert sha(archive) == (base / "SHA256SUMS").read_text().split()[0]
    data = dict(
        archive=str(archive.relative_to(LOCAL.parent.parent)),
        archive_sha256=sha(archive),
        size=archive.stat().st_size,
        runs=[],
    )
    with tempfile.TemporaryDirectory(
        dir="/tmp", prefix="stericx-inspect-"
    ) as temporary:
        root = Path(temporary)
        with tarfile.open(archive) as tar:
            assert all(
                m.isfile() and m.name.startswith("stericx-restricted/") for m in tar
            )
            tar.extractall(root, filter="data")
        kit = root / "stericx-restricted"
        data["manifest_sha256"] = sha(kit / "manifest.json")
        data["files"] = len(json.loads((kit / "manifest.json").read_text())["files"])
        (wheel,) = kit.glob("*.whl")
        env = dict(
            os.environ,
            PYTHONDONTWRITEBYTECODE="1",
            UV_OFFLINE="1",
            UV_PYTHON_DOWNLOADS="never",
            TMPDIR=str(root),
            RAYON_NUM_THREADS="2",
        )
        for key in ["PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "PYTHONOPTIMIZE"]:
            env.pop(key, None)

        def run(label, cmd, success=True, trace=False):
            path = evidence / (label + ".trace")
            if trace:
                cmd = [
                    "strace",
                    "-f",
                    "-qq",
                    "-e",
                    "trace=network",
                    "-o",
                    str(path),
                    *cmd,
                ]
            result = subprocess.run(
                cmd, env=env, cwd=kit, capture_output=True, timeout=120
            )
            log = evidence / (label + ".log")
            log.write_bytes(result.stdout + result.stderr)
            row = dict(name=label, exit=result.returncode, log_sha256=sha(log))
            if trace:
                text = path.read_text()
                row.update(
                    trace_sha256=sha(path),
                    network_syscall_lines=sum(
                        " --- SIG" not in line for line in text.splitlines()
                    ),
                    local_socket_pairs=text.count("socketpair(AF_UNIX"),
                    internet_calls=sum("AF_INET" in line for line in text.splitlines()),
                )
            data["runs"].append(row)
            (evidence / "receipt.json").write_text(json.dumps(data, indent=2) + "\n")
            print(label, result.returncode, row.get("internet_calls", ""), flush=True)
            if trace and (
                row["internet_calls"]
                or row["network_syscall_lines"] != row["local_socket_pairs"]
            ):
                raise RuntimeError(f"review network trace for {label}")
            if (result.returncode == 0) != success:
                raise RuntimeError(log.read_text()[-1024:])
            return result.stdout

        verify = [sys.executable, "-I", "-B", "verify.py"]
        run("verify", verify)
        fixture = kit / "data/ph3.xyz"
        raw = fixture.read_bytes()
        fixture.write_bytes(raw + b" ")
        run("tamper", verify, False)
        fixture.write_bytes(raw)
        link = kit / "extra"
        link.symlink_to("stericx")
        run("link", verify, False)
        link.unlink()
        run("verify_restored", verify)
        for version in ["3.11", "3.12", "3.13", "3.14"]:
            v = root / ("env" + version)
            py = str(v / "bin/python")
            dest = root / ("tests" + version)
            run(
                "venv" + version,
                ["uv", "venv", "--offline", "--no-cache", "--python", version, str(v)],
            )
            run(
                "install" + version,
                [
                    "uv",
                    "pip",
                    "install",
                    "--offline",
                    "--no-cache",
                    "--python",
                    py,
                    "--no-deps",
                    str(wheel),
                ],
                trace=True,
            )
            run(
                "runtime" + version,
                [
                    py,
                    "-I",
                    "-B",
                    "-c",
                    "import sys,stericx; print(sys.version); "
                    'assert not hasattr(stericx._native,"assess_feature_domain")',
                ],
            )
            run("validate" + version, [py, "validate.py", str(dest)], trace=True)
            check = json.loads((dest / "validation.json").read_text())
            assert (
                check["passed"]
                and check["native_sha256"]
                == json.loads((kit / "results/validation.json").read_text())[
                    "native_sha256"
                ]
            )
            run(
                "workflow" + version,
                [
                    py,
                    "workflow_test.py",
                    "./stericx",
                    str(root / ("controls" + version)),
                ],
                trace=True,
            )
            if version == "3.12":
                run(
                    "cli",
                    [
                        "./stericx",
                        "descriptors",
                        str(dest / "examples/synthetic_a.xyz"),
                        "--donor-index",
                        "0",
                        "--reference-index",
                        "1",
                        "--center-distance",
                        "2.28",
                        "--format",
                        "json",
                    ],
                    trace=True,
                )
                requests = root / "local.jsonl"
                run(
                    "generate",
                    [py, "synthetic_inputs.py", str(requests), "--calculations", "100"],
                )
                run(
                    "batch",
                    [
                        py,
                        "benchmark.py",
                        str(requests),
                        str(root / "one"),
                        "--threads",
                        "1",
                        "--batch",
                        "32",
                    ],
                    trace=True,
                )
                run(
                    "repeat",
                    [
                        py,
                        "benchmark.py",
                        str(requests),
                        str(root / "two"),
                        "--threads",
                        "2",
                        "--batch",
                        "32",
                        "--against",
                        str(root / "one"),
                    ],
                    trace=True,
                )
                run(
                    "table",
                    [
                        py,
                        "table.py",
                        str(root / "two/results.jsonl"),
                        str(root / "table.csv"),
                    ],
                )
                assert len((root / "table.csv").read_text().splitlines()) == 101
                example = (
                    (kit / "INTEGRATION_GUIDE.md")
                    .read_text()
                    .split("~~~python\n")[1]
                    .split("~~~")[0]
                )
                run("snippet", [py, "-c", example])
            run(
                "uninstall" + version,
                ["uv", "pip", "uninstall", "--offline", "--python", py, "stericx"],
            )
            run(
                "removed" + version,
                [
                    py,
                    "-I",
                    "-c",
                    "import importlib.util; "
                    'assert importlib.util.find_spec("stericx") is None',
                ],
            )
            shutil.rmtree(v)
        run("verify_end", verify)
        data["interpreters"] = {
            v: (evidence / ("runtime" + v + ".log")).read_text().split()[0]
            for v in ["3.11", "3.12", "3.13", "3.14"]
        }
    data["temporary_directory_removed"] = not root.exists()
    data["complete"] = True
    (evidence / "receipt.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()

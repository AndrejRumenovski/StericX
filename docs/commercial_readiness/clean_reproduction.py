"""Restore committed source and build/test locally with explicitly cached tools.

Fresh checkout, target directories and Python environments; Cargo/uv dependency
caches are reused offline and are recorded, not represented as an air-gapped VM.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out / "source"
    source.mkdir()
    receipt = dict(
        complete=False,
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        runs=[],
        limitation=(
            "Same Linux host and existing offline dependency/tool caches; "
            "fresh source, build outputs and environments"
        ),
    )
    env = dict(
        os.environ,
        CARGO_NET_OFFLINE="true",
        UV_CACHE_DIR=str(ROOT / ".stericx/commercial_readiness/uv_cache"),
    )
    env.pop("PYTHONPATH", None)
    env.pop("CARGO_TARGET_DIR", None)
    env.pop("STERICX_PROFILE_PATH", None)

    def save():
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")

    def run(name, command, cwd=out):
        started = time.perf_counter()
        with (
            (out / (name + ".stdout")).open("wb") as stdout,
            (out / (name + ".stderr")).open("wb") as stderr,
        ):
            result = subprocess.run(
                list(map(str, command)),
                cwd=cwd,
                env=env,
                stdout=stdout,
                stderr=stderr,
                check=False,
            )
        receipt["runs"].append(
            dict(
                name=name,
                command=list(map(str, command)),
                cwd=str(cwd),
                returncode=result.returncode,
                wall_seconds=time.perf_counter() - started,
            )
        )
        save()
        result.check_returncode()
        print(name, flush=True)

    # Restore committed source and the historical local-only test corpus.
    # This verification checkout is not a distributable source/evaluation package.
    with (out / "source.tar").open("wb") as stream:
        subprocess.run(
            [
                "git",
                "archive",
                "HEAD",
                "Cargo.toml",
                "Cargo.lock",
                "src",
                "tests",
                "examples",
                "python",
                "LICENSE-MIT",
                "LICENSE-APACHE",
                "THIRD_PARTY_NOTICES.txt",
                "README.md",
                "docs/commercial_readiness/evaluation",
                "data/conformers",
            ],
            cwd=ROOT,
            stdout=stream,
            check=True,
        )
    with tarfile.open(out / "source.tar") as archive:
        archive.extractall(source, filter="data")
    receipt["archive_sha256"] = hashlib.sha256(
        (out / "source.tar").read_bytes()
    ).hexdigest()
    run(
        "source_cli_build",
        [
            "cargo",
            "+1.85.0",
            "build",
            "--release",
            "--locked",
            "--offline",
            "--no-default-features",
            "--features",
            "cli",
            "--target-dir",
            out / "native_target",
        ],
        source,
    )
    run(
        "source_library_tests",
        [
            "cargo",
            "+1.85.0",
            "test",
            "--locked",
            "--offline",
            "--no-default-features",
            "--lib",
            "--target-dir",
            out / "native_target",
        ],
        source,
    )
    cli = out / "native_target/release/stericx"
    run("cli_help", [cli, "--help"])
    # Build Python from the separately restored source, offline.
    maturin = ROOT / ".stericx/paton/python-build/bin/maturin"
    env["CARGO_TARGET_DIR"] = str(out / "wheel_target")
    run(
        "source_wheel_build",
        [
            maturin,
            "build",
            "--release",
            "--locked",
            "--offline",
            "--out",
            out / "wheels",
        ],
        source / "python",
    )
    del env["CARGO_TARGET_DIR"]
    (wheel,) = (out / "wheels").glob("*.whl")
    receipt["wheel"] = dict(
        name=wheel.name,
        bytes=wheel.stat().st_size,
        sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
    )
    evaluation = source / "docs/commercial_readiness/evaluation"
    for version in ["3.11", "3.12", "3.13", "3.14"]:
        venv = out / ("python_" + version)
        run("venv_" + version, ["uv", "venv", "--offline", "--python", version, venv])
        py = venv / "bin/python"
        run(
            "install_" + version,
            ["uv", "pip", "install", "--offline", "--no-deps", "--python", py, wheel],
        )
        run(
            "import_" + version,
            [
                py,
                "-I",
                "-c",
                "import importlib.util,stericx,sys; "
                "print(sys.version,stericx.__file__); "
                "assert importlib.util.find_spec('numpy') is None; "
                "assert importlib.util.find_spec('rdkit') is None",
            ],
        )
        run(
            "examples_" + version,
            [py, evaluation / "examples.py", out / ("examples_" + version)],
        )
        run(
            "evaluation_checks_" + version,
            [
                py,
                evaluation / "validate_evaluation.py",
                out / ("validation_" + version),
            ],
        )
    run(
        "cli_descriptors",
        [
            cli,
            "descriptors",
            out / "examples_3.12/synthetic_a.xyz",
            "--donor-index",
            "0",
            "--reference-index",
            "1",
            "--format",
            "json",
        ],
    )
    consumer = out / "rust_consumer"
    (consumer / "src").mkdir(parents=True)
    (consumer / "Cargo.toml").write_text(
        '[package]\nname="stericx-local-consumer"\nversion="0.0.0"\nedition="2024"\npublish=false\n[dependencies]\nsteric_x={path="../source",default-features=false}\n'
    )
    # Reuse the frozen graph as an input; the local consumer adds only itself.
    shutil.copy2(source / "Cargo.lock", consumer / "Cargo.lock")
    (consumer / "src/main.rs").write_text(
        "use steric_x::{geometry::parse_xyz,SterimolCalculator};\n"
        'fn main(){ let m=parse_xyz("2\\naxis\\nC 0 0 0\\nC 0 0 1.5\\n").unwrap(); '
        "let v=SterimolCalculator::compute(&m,0,1).unwrap(); "
        'assert!((v.l-3.2).abs()<1e-6); println!("{:?}",v); }\n'
    )
    run(
        "rust_consumer",
        [
            "cargo",
            "+1.85.0",
            "run",
            "--offline",
            "--target-dir",
            out / "consumer_target",
        ],
        consumer,
    )
    import tomllib

    original = tomllib.loads((source / "Cargo.lock").read_text())["package"]
    observed = tomllib.loads((consumer / "Cargo.lock").read_text())["package"]
    allowed = {(r["name"], r["version"], r.get("checksum")) for r in original}
    assert all(
        (r["name"], r["version"], r.get("checksum")) in allowed
        for r in observed
        if r.get("source")
    )
    receipt["consumer_external_dependencies_unchanged"] = True
    receipt["complete"] = True
    save()


if __name__ == "__main__":
    main()

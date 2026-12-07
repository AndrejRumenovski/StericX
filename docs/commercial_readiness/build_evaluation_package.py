"""Create and locally validate an explicit-allowlist, unpublished evaluation bundle."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    bundle = out / "stericx-evaluation"
    bundle.mkdir()
    clean = ROOT / ".stericx/commercial_readiness/clean_reproduction_v2"
    receipt = dict(
        complete=False,
        published=False,
        external_distribution_authorized=False,
        source_commit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        native_artifact_source_commit=json.loads((clean / "receipt.json").read_text())[
            "source_commit"
        ],
        files={},
        validation=[],
    )

    def copy(source, relative):
        destination = bundle / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        receipt["files"][str(relative)] = dict(
            bytes=source.stat().st_size, sha256=sha(source)
        )

    (wheel,) = (clean / "wheels").glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        assert all(
            n.startswith(("stericx/", "stericx-0.4.0rc1.dist-info/")) for n in names
        )
        assert not any(
            "__pycache__" in n or n.endswith((".xyz", ".sdf", ".cube")) for n in names
        )
    copy(wheel, Path("wheels") / wheel.name)
    copy(clean / "native_target/release/stericx", Path("bin/stericx"))
    for name in ["LICENSE-MIT", "LICENSE-APACHE", "THIRD_PARTY_NOTICES.txt"]:
        copy(ROOT / name, Path(name))
    docs = ROOT / "docs/commercial_readiness"
    # Documentation may cite larger repository-only evidence; molecular archives
    # and historical/research input datasets are deliberately outside this list.
    for name in [
        "PRODUCTION_GUIDE.md",
        "API_CONTRACT.md",
        "SCIENTIFIC_SPECIFICATION.md",
        "PRODUCT_BOUNDARY.md",
        "PLATFORM_SUPPORT.md",
        "LICENSE_AUDIT.md",
        "SECURITY_AUDIT.md",
        "CLAIMS_REGISTER.md",
        "INDUSTRIAL_BENCHMARKS.md",
        "VALUE_MODEL.md",
        "CUSTOMER_USE_CASES.md",
        "FINAL_REPORT.md",
    ]:
        copy(docs / name, Path("docs/commercial_readiness") / name)
    for name in [
        "README.md",
        "evaluate.py",
        "synthetic_inputs.py",
        "examples.py",
        "validate_evaluation.py",
        "advanced_workloads.py",
        "data/ph3.xyz",
        "data/ph3_pyscf.json",
        "data/ph3_calculation.json",
        "data/PROVENANCE.json",
    ]:
        copy(
            docs / "evaluation" / name,
            Path("docs/commercial_readiness/evaluation") / name,
        )
    copy(
        docs / "results/dependency_licenses.json",
        Path("provenance/dependency_licenses.json"),
    )
    copy(clean / "receipt.json", Path("provenance/clean_reproduction.json"))
    readme = """# Local StericX evaluation candidate

This package is unpublished and not authorized for external distribution.
Ownership/dataset-rights review and explicit authorization remain prerequisites.
Existing project licenses are unchanged. It contains a Linux x86-64 CLI, a
CPython 3.11-3.14 abi3 wheel tagged manylinux_2_35_x86_64, original synthetic
examples, saved PH3 parser demonstration, documentation and notices.

From this extracted directory, with Python/venv/pip already installed:

```sh
python3 -m venv evaluation_env
evaluation_env/bin/python -m pip install --no-index --no-deps wheels/*.whl
evaluation_python=evaluation_env/bin/python
evaluation_dir=docs/commercial_readiness/evaluation
$evaluation_python "$evaluation_dir/examples.py" examples_output
$evaluation_python "$evaluation_dir/validate_evaluation.py" validation_output
$evaluation_python "$evaluation_dir/synthetic_inputs.py" inputs.jsonl --calculations 100
$evaluation_python "$evaluation_dir/evaluate.py" inputs.jsonl report_output --threads 2
bin/stericx descriptors examples_output/synthetic_a.xyz \\
  --donor-index 0 --reference-index 1 --format json
```

Every output directory must be new. Replace generated requests with your own
local FeatureRequest JSONL to evaluate private data. Nothing is uploaded.
Read report.json failure/unmet counts and each result; exit 3 means completed
processing with failed records or unmet targets. Full definitions and privacy
limits are in docs/commercial_readiness/PRODUCTION_GUIDE.md and API_CONTRACT.md.
No solver or mandatory NumPy/pandas/RDKit installation is needed.

The manifest records exact bundled files/hashes. It is an integrity list, not a
digital signature or legal clearance. Documentation references to historical
receipts, tests or research campaigns resolve in the source repository at the
recorded commits; those archives/datasets are not redistributed in this bundle.
Keep outputs under your own access and retention policy. Remove the dedicated
environment and chosen outputs to uninstall; no system service is installed.
"""
    (bundle / "README.md").write_text(readme)
    receipt["files"]["README.md"] = dict(
        bytes=(bundle / "README.md").stat().st_size, sha256=sha(bundle / "README.md")
    )
    (bundle / "manifest.json").write_text(
        json.dumps(
            {k: v for k, v in receipt.items() if k not in {"complete", "validation"}},
            indent=2,
        )
        + "\n"
    )
    archive_path = out / "stericx-evaluation-linux-x86_64.tar.gz"
    with (
        archive_path.open("wb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as compressed,
    ):
        with tarfile.open(fileobj=compressed, mode="w") as tar:
            tar.add(bundle, arcname=bundle.name)
    restored = out / "restored"
    restored.mkdir()
    with tarfile.open(archive_path) as tar:
        tar.extractall(restored, filter="data")
    installed = restored / bundle.name
    for name, meta in receipt["files"].items():
        assert sha(installed / name) == meta["sha256"]

    def run(name, argv):
        with (
            (out / (name + ".stdout")).open("w") as stdout,
            (out / (name + ".stderr")).open("w") as stderr,
        ):
            result = subprocess.run(
                list(map(str, argv)),
                cwd=installed,
                stdout=stdout,
                stderr=stderr,
                env={k: v for k, v in os.environ.items() if k != "PYTHONPATH"},
            )
        receipt["validation"].append(
            dict(name=name, argv=list(map(str, argv)), returncode=result.returncode)
        )
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        result.check_returncode()

    venv = out / "isolated_environment"
    run("environment", ["uv", "venv", "--offline", "--python", "3.12", venv])
    py = venv / "bin/python"
    run(
        "install",
        [
            "uv",
            "pip",
            "install",
            "--offline",
            "--no-deps",
            "--python",
            py,
            installed / "wheels" / wheel.name,
        ],
    )
    runner = installed / "docs/commercial_readiness/evaluation"
    run("examples", [py, runner / "examples.py", out / "examples"])
    run("adversarial", [py, runner / "validate_evaluation.py", out / "adversarial"])
    run(
        "generate",
        [
            py,
            runner / "synthetic_inputs.py",
            out / "inputs.jsonl",
            "--calculations",
            100,
        ],
    )
    run(
        "evaluate",
        [
            py,
            runner / "evaluate.py",
            out / "inputs.jsonl",
            out / "evaluation",
            "--threads",
            2,
        ],
    )
    run(
        "cli",
        [
            installed / "bin/stericx",
            "descriptors",
            out / "examples/synthetic_a.xyz",
            "--donor-index",
            0,
            "--reference-index",
            1,
            "--format",
            "json",
        ],
    )
    receipt.update(
        complete=True,
        archive=dict(
            path=str(archive_path),
            bytes=archive_path.stat().st_size,
            sha256=sha(archive_path),
        ),
    )
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt["archive"]))


if __name__ == "__main__":
    main()

"""Verify final local deliverables and seal evidence without rewriting history."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/commercial_readiness"
LOCAL = ROOT / ".stericx/commercial_readiness"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while data := stream.read(1048576):
            h.update(data)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    documents = [
        "BASELINE",
        "FEATURE_AUDIT",
        "PRODUCT_BOUNDARY",
        "CONSOLIDATION",
        "SCIENTIFIC_SPECIFICATION",
        "REFERENCE_DISCREPANCIES",
        "NUMERICAL_ASSURANCE",
        "EXPERIMENTAL_EVIDENCE",
        "INDUSTRIAL_BENCHMARKS",
        "API_CONTRACT",
        "SECURITY_AUDIT",
        "PLATFORM_SUPPORT",
        "LICENSE_AUDIT",
        "CUSTOMER_USE_CASES",
        "VALUE_MODEL",
        "PACKAGING",
        "PRODUCTION_GUIDE",
        "CLAIMS_REGISTER",
        "FINAL_REPORT",
    ]
    for name in documents:
        assert (DOC / (name + ".md")).stat().st_size > 100
    checks = [
        "final_rust_all_check",
        "final_clippy_check",
        "clean_reproduction_final_check",
        "clean_wheel_full_tests",
        "buffered_evaluation_check",
        "buffered_advanced_check",
        "evaluation_package_final_check",
        "competitor_preflight_check",
        "windows_cross_clean_check",
        "macos_arm_cross_check",
        "final_adapter_recheck",
    ]
    verified = {}
    for name in checks:
        path = DOC / "results" / (name + ".json")
        receipt = json.loads(path.read_text())
        assert receipt["returncode"] == 0, name
        folder = LOCAL / "checks" / name
        for file, metadata in receipt["files"].items():
            assert sha(folder / file) == metadata["sha256"], (name, file)
        verified[name] = dict(
            sha256=sha(path),
            source_commit=receipt["source_commit"],
            source_manifest_sha256=receipt["source_manifest_sha256"],
        )
    stdout = (LOCAL / "checks/final_rust_all_check/stdout.txt").read_text()
    rust_tests = sum(map(int, re.findall(r"test result: ok\. (\d+) passed", stdout)))
    assert rust_tests == 418
    assert (
        "74 passed" in (LOCAL / "checks/clean_wheel_full_tests/stdout.txt").read_text()
    )
    replay = json.loads((DOC / "results/security/historical_exact.json").read_text())
    assert (
        replay["exact"] and replay["total_rows"] == 128021 and not replay["differences"]
    )
    package = json.loads((DOC / "results/evaluation_package.json").read_text())
    assert package["complete"] and not package["published"]
    assert not package["external_distribution_authorized"]
    assert sha(Path(package["archive"]["path"])) == package["archive"]["sha256"]
    assert all(row["returncode"] == 0 for row in package["validation"])
    bundle = Path(package["archive"]["path"]).parent / "stericx-evaluation"
    for relative, metadata in package["files"].items():
        assert sha(bundle / relative) == metadata["sha256"]
    actual = {str(p.relative_to(bundle)) for p in bundle.rglob("*") if p.is_file()}
    assert actual == set(package["files"]) | {"manifest.json"}
    # Native algorithms/Python bindings remain the security-validated bytes.
    security = json.loads((DOC / "results/security_rust_all.json").read_text())
    source_differences = [
        name
        for name, value in security["source_files"].items()
        if name.startswith(("src/", "python/")) and sha(ROOT / name) != value
    ]
    assert source_differences == ["src/commands/coordinate_files.rs"], (
        source_differences
    )
    # This only changed Unix test-module gating; inspect its exact tracked diff.
    portability_diff = subprocess.check_output(
        ["git", "diff", "3d6be52d", "HEAD", "--", "src/commands/coordinate_files.rs"],
        cwd=ROOT,
        text=True,
    )
    assert "#[cfg(all(test, unix))]" in portability_diff
    current = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    tracked = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .split("\0")
    )
    selected = [
        name
        for name in tracked
        if name
        and (
            name.startswith(
                ("src/", "python/", "tests/", "examples/", "docs/commercial_readiness/")
            )
            or name
            in {
                "Cargo.toml",
                "Cargo.lock",
                "pyproject.toml",
                "uv.lock",
                "README.md",
                "LICENSE-MIT",
                "LICENSE-APACHE",
                "THIRD_PARTY_NOTICES.txt",
            }
        )
    ]
    selected = [
        name for name in selected if (ROOT / name).resolve() != args.output.resolve()
    ]
    result = dict(
        complete=True,
        source_commit=current,
        documents=documents,
        classification="Commercial evaluation candidate within defined local scope",
        external_distribution_blocked=True,
        rust_tests=rust_tests,
        python_tests=74,
        historical_exact_outputs=replay["total_rows"],
        verified_checks=verified,
        package=package["archive"],
        source_changes_since_security_scope=source_differences,
        portability_diff=portability_diff,
        files={
            name: dict(bytes=(ROOT / name).stat().st_size, sha256=sha(ROOT / name))
            for name in sorted(selected)
        },
        limitations=[
            "Historical baseline seal remains authoritative for repository archives",
            "This seal does not include itself; its containing Git commit binds it",
            "Local assessment is not legal/customer/platform-runtime clearance",
        ],
    )
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(
        json.dumps(
            {
                k: result[k]
                for k in [
                    "complete",
                    "source_commit",
                    "classification",
                    "rust_tests",
                    "python_tests",
                    "historical_exact_outputs",
                ]
            }
        )
    )


if __name__ == "__main__":
    main()

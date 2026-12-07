"""Install local wheels into fresh offline environments and test both boundaries."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / ".stericx/commercial_readiness"


def run(argv, **kwargs):
    print("command:", json.dumps([str(a) for a in argv]), flush=True)
    return subprocess.run(argv, check=True, cwd=LOCAL, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=["production", "research"])
    parser.add_argument(
        "--run-name", help="Fresh wheel/environment/report directory name"
    )
    args = parser.parse_args()
    name = args.run_name or args.variant
    if Path(name).name != name or name in {"", ".", ".."}:
        parser.error("run-name must be a simple directory name")
    wheels = list((LOCAL / "wheels" / name).glob("*.whl"))
    if len(wheels) != 1:
        raise ValueError("Expected exactly one freshly built wheel for this variant")
    wheel = wheels[0]
    with zipfile.ZipFile(wheel) as archive:
        members = archive.namelist()
        assert not any(
            "__pycache__" in p or p.endswith((".pyc", ".pyo")) for p in members
        )
        assert not any(p.startswith(("tests/", "docs/", "studies/")) for p in members)
        for filename in ["LICENSE-MIT", "LICENSE-APACHE", "THIRD_PARTY_NOTICES.txt"]:
            selected = [p for p in members if p.endswith("/licenses/" + filename)]
            assert len(selected) == 1, (filename, selected)
            assert (
                archive.read(selected[0])
                == (ROOT / "python/licenses" / filename).read_bytes()
            )
        for filename in ["LICENSE-MIT", "LICENSE-APACHE"]:
            assert (ROOT / "python/licenses" / filename).read_bytes() == (
                ROOT / filename
            ).read_bytes()
        assert any(p.endswith(".cyclonedx.json") for p in members)
    env = LOCAL / "envs" / name
    if env.exists():
        raise FileExistsError(env)
    run(["uv", "venv", "--offline", "--python", sys.executable, str(env)])
    py = env / "bin/python"
    run(
        [
            "uv",
            "pip",
            "install",
            "--offline",
            "--python",
            str(py),
            "--no-deps",
            str(wheel),
        ]
    )
    # This executes before any optional Python dependency is installed.
    smoke = """
import importlib.util, pathlib, sys, stericx
assert pathlib.Path(stericx.__file__).is_relative_to(pathlib.Path(sys.prefix))
assert importlib.util.find_spec("numpy") is None
assert importlib.util.find_spec("rdkit") is None
m = stericx.Molecule.from_xyz_string("2\\naxis\\nC 0 0 0\\nC 0 0 1.5\\n")
v = m.descriptors(stericx.DescriptorOptions(donor_index=0, reference_index=1))
assert abs(v.sterimol.require().l - 3.2) < 1e-6
print("installed_module:", stericx.__file__)
print("optional_research:", hasattr(stericx._native, "assess_feature_domain"))
assert hasattr(stericx._native, "assess_feature_domain") == RESEARCH
""".replace("RESEARCH", repr(args.variant == "research"))
    environment = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    run([str(py), "-I", "-c", smoke], env=environment)
    run(
        [
            "uv",
            "pip",
            "install",
            "--offline",
            "--python",
            str(py),
            "pytest",
            "numpy",
            "pandas",
            "rdkit",
        ]
    )
    run(
        [
            str(py),
            "-I",
            "-m",
            "pytest",
            "--import-mode=importlib",
            "-q",
            str(ROOT / "python/tests"),
        ],
        env=environment,
    )
    frozen = run(
        ["uv", "pip", "freeze", "--python", str(py)], capture_output=True, text=True
    ).stdout
    with zipfile.ZipFile(wheel) as archive:
        entries = {row.filename: row.file_size for row in archive.infolist()}
    report = dict(
        variant=args.variant,
        wheel=str(wheel.relative_to(ROOT)),
        sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
        bytes=wheel.stat().st_size,
        entries=entries,
        installed_packages=frozen.splitlines(),
        fresh_environment=str(env),
        no_optional_dependency_smoke=True,
        python_tests_passed=True,
    )
    path = ROOT / "docs/commercial_readiness/results" / f"{name}_wheel_validation.json"
    with path.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

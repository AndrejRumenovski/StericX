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
    args = parser.parse_args()
    wheels = list((LOCAL / "wheels" / args.variant).glob("*.whl"))
    if len(wheels) != 1:
        raise ValueError("Expected exactly one freshly built wheel for this variant")
    wheel = wheels[0]
    env = LOCAL / "envs" / args.variant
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
    path = (
        ROOT
        / "docs/commercial_readiness/results"
        / f"{args.variant}_wheel_validation.json"
    )
    with path.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

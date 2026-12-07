"""Build the unchanged matched-volume adapter against current production code.

Scientific preflight is untimed. Timing is a separate explicit phase using the
unchanged historical host-admission controller and its original tolerances.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["build", "preflight", "timing"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    old = ROOT / ".stericx/ultimate_engine"
    if args.phase == "build":
        source = old / "competitive_warm/observer/src/bin/volume_workflow.rs"
        (out / "src").mkdir()
        shutil.copy2(source, out / "src/main.rs")
        (out / "Cargo.toml").write_text(
            '[package]\nname="volume-workflow"\nversion="0.0.0"\n'
            'edition="2024"\npublish=false\n[dependencies]\n'
            + "steric_x={path="
            + json.dumps(str(ROOT))
            + ',default-features=false}\nrayon="=1.12.0"\n'
            + 'serde_json={version="=1.0.157",features=["float_roundtrip"]}\n'
            + '[profile.release]\nlto="thin"\ncodegen-units=1\n'
        )
        shutil.copy2(ROOT / "Cargo.lock", out / "Cargo.lock")
        command = ["cargo", "build", "--offline", "--release"]
        result = subprocess.run(command, cwd=out, check=False)
        result.check_returncode()
        packages = tomllib.loads((out / "Cargo.lock").read_text())["package"]
        allowed = {
            (r["name"], r["version"], r.get("checksum"))
            for r in tomllib.loads((ROOT / "Cargo.lock").read_text())["package"]
        }
        assert all(
            (r["name"], r["version"], r.get("checksum")) in allowed
            for r in packages
            if r.get("source")
        )
        receipt = dict(
            complete=True,
            unchanged_adapter_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            external_dependencies_match=True,
            command=command,
        )
    else:
        if args.build is None:
            parser.error("--build required for preflight/timing")
        binary = args.build.resolve() / "target/release/volume-workflow"
        command = [
            str(ROOT / ".stericx/paton/reference/venv/bin/python"),
            str(ROOT / "docs/ultimate_engine/competitive_measure.py"),
            args.phase,
            "--native",
            str(binary),
            "--gate",
            str(old / "competitive_gate/summary.json"),
            "--preflight",
            str(old / "competitive_warm_preflight/summary.json"),
            "--output",
            str(out / "measurement"),
        ]
        result = subprocess.run(command, check=False)
        receipt = dict(
            complete=result.returncode == 0,
            command=command,
            returncode=result.returncode,
            native_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
        )
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    if args.phase != "build":
        result.check_returncode()


if __name__ == "__main__":
    main()

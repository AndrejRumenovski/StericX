"""Preserve cached dependency license texts; never infer redistribution clearance."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARKERS = ("license", "licence", "copying", "copyright", "notice")


def main():
    graphs = {}
    packages = {}
    for name, manifest in [("rust", "Cargo.toml"), ("python", "python/Cargo.toml")]:
        argv = [
            "cargo",
            "metadata",
            "--manifest-path",
            manifest,
            "--locked",
            "--offline",
            "--all-features",
            "--format-version",
            "1",
        ]
        metadata = json.loads(subprocess.check_output(argv, cwd=ROOT))
        graphs[name] = dict(command=argv, packages=[])
        sections = [
            "StericX third-party license notices\n",
            "Generated from the locked Cargo graph including optional research and "
            "build dependencies. A listing does not assert that a component is "
            "present in every binary. Original texts are reproduced unchanged. "
            "These notices do not change StericX's own licensing terms.\n",
        ]
        for package in sorted(
            metadata["packages"], key=lambda p: (p["name"], p["version"])
        ):
            if package["source"] is None:
                continue
            identity = package["name"] + "@" + package["version"]
            graphs[name]["packages"].append(identity)
            base = Path(package["manifest_path"]).parent
            paths = sorted(
                p
                for p in base.rglob("*")
                if p.is_file() and p.name.lower().startswith(MARKERS)
            )
            if package.get("license_file"):
                paths = sorted(set(paths) | {base / package["license_file"]})
            if not paths:
                raise ValueError(f"No local license text found: {identity}")
            row = dict(
                name=package["name"],
                version=package["version"],
                declared_license=package["license"],
                repository=package["repository"],
                registry_source=package["source"],
                files=[],
            )
            sections.append(
                f"\n{'=' * 72}\n{identity}\nDeclared license: {package['license']}\n"
            )
            for path in paths:
                content = path.read_bytes()
                row["files"].append(
                    dict(
                        path=str(path.relative_to(base)),
                        bytes=len(content),
                        sha256=hashlib.sha256(content).hexdigest(),
                    )
                )
                sections.append(f"\n--- {path.relative_to(base)} ---\n")
                sections.append(content.decode("utf-8"))
                sections.append("\n")
            packages[identity] = row
        destination = ROOT / (
            "python/licenses/THIRD_PARTY_NOTICES.txt"
            if name == "python"
            else "THIRD_PARTY_NOTICES.txt"
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("".join(sections))
        graphs[name]["notices"] = dict(
            path=str(destination.relative_to(ROOT)),
            sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
        )
    # Exact copies permit Python's metadata to use project-relative paths.
    for name in ["LICENSE-MIT", "LICENSE-APACHE"]:
        (ROOT / "python/licenses" / name).write_bytes((ROOT / name).read_bytes())
    report = dict(
        scope=(
            "Declared cached-package licenses/texts; "
            "ownership and legal review remain separate."
        ),
        graphs=graphs,
        packages=packages,
    )
    path = ROOT / "docs/commercial_readiness/results/dependency_licenses.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                "unique_packages": len(packages),
                "graphs": {k: len(v["packages"]) for k, v in graphs.items()},
            }
        )
    )


if __name__ == "__main__":
    main()

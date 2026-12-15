"""Assemble a restricted, allowlisted archive locally, without registry operations."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import tomllib
import zipfile
from pathlib import Path

from requalify import BASE, LOCAL, OLD, ROOT

HOLD = "NOT CLEARED FOR EXTERNAL DISTRIBUTION"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    info = json.loads((OLD / "results/dependency_licenses.json").read_text())
    result = {}
    for name, manifest, extra in [
        ("cli", "Cargo.toml", ["--features", "cli"]),
        ("wheel", "python/Cargo.toml", []),
    ]:
        command = [
            "cargo",
            "tree",
            "--locked",
            "--offline",
            "--no-default-features",
            "--manifest-path",
            manifest,
            *extra,
            "--prefix",
            "none",
            "--edges",
            "normal,build",
        ]
        lines = subprocess.check_output(command, text=True).splitlines()
        selected = {
            line.split()[0] + "@" + line.split()[1].removeprefix("v") for line in lines
        }
        lock = Path(manifest).with_suffix(".lock")
        packages = {}
        for p in tomllib.loads(lock.read_text())["package"]:
            key = p["name"] + "@" + p["version"]
            if key in selected:
                if "source" in p:
                    entry = info["packages"][key]
                    packages[key] = dict(
                        license=entry["declared_license"],
                        source=entry["repository"],
                        registry=p["source"],
                        checksum=p["checksum"],
                        notices=entry["files"],
                    )
                else:
                    packages[key] = dict(license="MIT OR Apache-2.0", source="local")
        if set(packages) != selected or any(
            x.startswith(("bytemuck@", "memmap2@")) for x in selected
        ):
            raise ValueError("unexpected graph")
        result[name] = dict(command=command, lock_sha256=sha(lock), packages=packages)
    for path, graph in [
        ("THIRD_PARTY_NOTICES.txt", "rust"),
        ("python/licenses/THIRD_PARTY_NOTICES.txt", "python"),
    ]:
        if sha(Path(path)) != info["graphs"][graph]["notices"]["sha256"]:
            raise ValueError(path)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name")
    name = p.parse_args().name
    if not re.fullmatch("[a-z0-9_-]+", name):
        p.error("simple local name required")
    os.umask(0o077)
    out = LOCAL / name
    out.mkdir()
    stage = out / "stericx-restricted"
    stage.mkdir()
    (stage / "results").mkdir()
    (stage / "data").mkdir()
    native = LOCAL / "native"
    build = json.loads((native / "build.json").read_text())
    (wheel,) = native.glob("*.whl")
    for path in (wheel, native / "stericx"):
        if sha(path) != build["hashes"][path.name]:
            raise ValueError("native build hash mismatch")
        shutil.copyfile(path, stage / path.name)
    (stage / "stericx").chmod(0o700)
    with zipfile.ZipFile(wheel) as z:
        allowed = {
            "stericx/" + n
            for n in ["__init__.py", "_types.py", "_native.abi3.so", "py.typed"]
        }
        dist = "stericx-0.4.0rc1.dist-info/"
        sbom = "sboms/stericx-python.cyclonedx.json"
        allowed.update(dist + n for n in ["RECORD", "METADATA", "WHEEL", sbom])
        for filename in ["LICENSE-MIT", "LICENSE-APACHE", "THIRD_PARTY_NOTICES.txt"]:
            path = dist + "licenses/licenses/" + filename
            if z.read(path) != (ROOT / "python/licenses" / filename).read_bytes():
                raise ValueError(filename)
            allowed.add(path)
            shutil.copyfile(ROOT / filename, stage / filename)
        if set(z.namelist()) != allowed or len(z.namelist()) != len(allowed):
            raise ValueError("unexpected wheel contents")
        (stage / "wheel.cyclonedx.json").write_bytes(z.read(dist + sbom))
    rust = (
        Path(
            subprocess.check_output(["rustc", "--print", "sysroot"], text=True).strip()
        )
        / "share/doc/rust"
    )
    shutil.copyfile(rust / "COPYRIGHT-library.html", stage / "COPYRIGHT-library.html")
    if subprocess.check_output(["rustc", "-Vv"], text=True) != build["compiler"]:
        raise ValueError("toolchain changed")
    bom = dict(
        scope=(
            "Linux x86-64, selected Cargo normal and build dependencies. "
            "System libraries supplied by host."
        ),
        compiler=build["compiler"],
        source=build["source_commit"],
        artifacts=build["hashes"],
        host_runtime=[
            "libgcc_s.so.1",
            "libm.so.6",
            "libc.so.6",
            "ld-linux-x86-64.so.2",
            "CPython 3.11-3.14 for wheel",
        ],
        graphs=inventory(),
    )
    (stage / "sbom.json").write_text(json.dumps(bom, indent=2) + "\n")
    for filename in [
        "benchmark.py",
        "reference.py",
        "validate.py",
        "verify.py",
        "workflow_test.py",
        "table.py",
    ]:
        shutil.copyfile(BASE / "kit" / filename, stage / filename)
    for filename in [
        "synthetic_inputs.py",
        "examples.py",
        "validate_evaluation.py",
        "evaluate.py",
        "data/ph3.xyz",
        "data/ph3_pyscf.json",
        "data/ph3_calculation.json",
        "data/PROVENANCE.json",
    ]:
        shutil.copyfile(OLD / "evaluation" / filename, stage / filename)
    for filename, digest in json.loads((stage / "data/PROVENANCE.json").read_text())[
        "files"
    ].items():
        if sha(stage / "data" / filename) != digest:
            raise ValueError(filename)
    for filename in ["validation.json", "workflow.json"]:
        shutil.copyfile(BASE / "results" / filename, stage / "results" / filename)
    docs = [
        BASE / (n + ".md")
        for n in (
            "INSTALL",
            "SUPPORTED_SCOPE",
            "INTEGRATION_GUIDE",
            "INDEPENDENT_EVALUATION",
            "DATA_PRIVACY",
            "SECURITY_QUALIFICATION",
            "PLATFORM_QUALIFICATION",
            "BENCHMARK_PROTOCOL",
        )
    ]
    docs.extend(OLD / n for n in ["SCIENTIFIC_SPECIFICATION.md", "API_CONTRACT.md"])

    def link(m):
        title, target = m.groups()
        if target.startswith("https://"):
            return m.group()
        if Path(target).name in {d.name for d in docs}:
            return f"[{title}]({Path(target).name})"
        if (stage / target).is_file():
            return m.group()
        return f"{title} (repository evidence, excluded)"

    for document in docs:
        body = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, document.read_text())
        (stage / document.name).write_text(body)
    paths = sorted(p for p in stage.rglob("*") if p.is_file())
    payload = {
        path.relative_to(stage).as_posix(): dict(
            bytes=path.stat().st_size, sha256=sha(path)
        )
        for path in paths
    }
    if any(Path.home().name.encode() in path.read_bytes() for path in paths):
        raise ValueError("developer home path")
    manifest = dict(restriction=HOLD, files=payload)
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    archive = out / "stericx-linux-x86_64-NOT-CLEARED.tar.gz"
    with tarfile.open(archive, "x:gz") as tar:
        for path in [*paths, stage / "manifest.json"]:
            entry = tar.gettarinfo(str(path), arcname=str(path.relative_to(out)))
            entry.uid = entry.gid = entry.mtime = 0
            entry.uname = entry.gname = ""
            entry.mode = 0o700 if path.name == "stericx" else 0o600
            with path.open("rb") as stream:
                tar.addfile(entry, stream)
    (out / "SHA256SUMS").write_text(f"{sha(archive)}  {archive.name}\n")
    print(archive, sha(archive))


if __name__ == "__main__":
    main()

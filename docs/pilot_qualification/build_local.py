"""Build from committed production source without embedding developer home paths."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from requalify import LOCAL, ROOT


def main():
    if shutil.disk_usage("/tmp").free < 4 * 2**30:
        raise RuntimeError("insufficient temporary build space")
    destination = LOCAL / "native"
    destination.mkdir()
    names = [
        "Cargo.toml",
        "Cargo.lock",
        "README.md",
        "LICENSE-*",
        "THIRD_PARTY_NOTICES.txt",
        "src",
        "python/pyproject.toml",
        "python/Cargo.toml",
        "python/Cargo.lock",
        "python/README.md",
        "python/licenses",
        "python/stericx",
        "python/rust",
    ]
    files = subprocess.check_output(
        ["git", "ls-files", "--", *names], text=True
    ).splitlines()
    if subprocess.call(["git", "diff", "--quiet", "HEAD", "--", *names]):
        raise ValueError("unexpected source edits")
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="stericx-build-") as tmp:
        folder = Path(tmp)
        for path in files:
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, folder / path)
        flags = [
            f"--remap-path-prefix={p}={label}"
            for p, label in [(Path.home(), "/builder"), (tmp, "/source")]
        ]
        env = dict(
            os.environ,
            CARGO_ENCODED_RUSTFLAGS="\x1f".join(flags),
            CARGO_BUILD_JOBS="3",
            CARGO_TARGET_DIR=str(folder / "target"),
        )
        commands = [
            [
                "cargo",
                "build",
                "--locked",
                "--offline",
                "--release",
                "--no-default-features",
                "--features",
                "cli",
            ],
            [
                str(ROOT / ".stericx/paton/python-build/bin/python"),
                "-m",
                "maturin",
                "build",
                "--locked",
                "--offline",
                "--release",
                "--out",
                str(destination),
            ],
        ]
        for cmd, cwd in zip(commands, [folder, folder / "python"], strict=True):
            subprocess.run(cmd, cwd=cwd, env=env, check=True, timeout=480)
        cli = destination / "stericx"
        shutil.copy2(folder / "target/release/stericx", cli)
        (wheel,) = destination.glob("*.whl")
        with zipfile.ZipFile(wheel) as z:
            entries = {n: z.read(n) for n in z.namelist()}
        for name, data in [("stericx", cli.read_bytes()), *entries.items()]:
            if any(
                s.encode() in data
                for s in [str(ROOT), str(Path.home()), Path.home().name]
            ):
                raise ValueError("workstation path in " + name)
        result = dict(
            source_commit=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip(),
            hashes={
                p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (cli, wheel)
            },
            sources=files,
            remapped=True,
            compiler=subprocess.check_output(["rustc", "-Vv"], text=True),
            tmp_bytes=sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()),
        )
        (destination / "build.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()

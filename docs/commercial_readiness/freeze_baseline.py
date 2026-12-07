"""Freeze the incoming checkout without modifying historical evidence."""

from __future__ import annotations

import hashlib
import json
import platform
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/commercial_readiness"
LOCAL = ROOT / ".stericx/commercial_readiness/baseline"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def command(argv):
    result = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True)
    return dict(
        argv=argv,
        returncode=result.returncode,
        stdout=result.stdout,
        stderr=result.stderr,
    )


def main():
    LOCAL.mkdir(parents=True, exist_ok=False)
    (DOC / "results").mkdir(exist_ok=True)
    head = command(["git", "rev-parse", "HEAD"])["stdout"].strip()
    index = subprocess.check_output(["git", "ls-files", "-s", "-z"], cwd=ROOT)
    (LOCAL / "tracked_index.z").write_bytes(index)
    paths = [row.split(b"\t", 1)[1].decode() for row in index.split(b"\0") if row]
    with (LOCAL / "source.tar").open("xb") as stream:
        subprocess.run(
            [
                "git",
                "archive",
                head,
                "src",
                "tests",
                "python",
                "examples",
                "Cargo.toml",
                "Cargo.lock",
                "LICENSE-MIT",
                "LICENSE-APACHE",
            ],
            cwd=ROOT,
            stdout=stream,
            check=True,
        )
    files = {
        name: dict(sha256=sha(ROOT / name), bytes=(ROOT / name).stat().st_size)
        for name in paths
        if (ROOT / name).is_file()
    }
    api = []
    for name in paths:
        if name.startswith(
            ("src/", "python/rust/", "python/stericx/")
        ) and name.endswith((".rs", ".py")):
            for line, text in enumerate((ROOT / name).read_text().splitlines(), 1):
                if re.search(
                    r"\bpub (?:async )?(?:fn|struct|enum|trait|type|const|mod|use)\b"
                    r"|^    def [^_]|^def [^_]|^class ",
                    text,
                ):
                    api.append(dict(path=name, line=line, declaration=text.strip()))
    historical = {
        str(p.relative_to(ROOT)): dict(sha256=sha(p), bytes=p.stat().st_size)
        for p in sorted(
            (ROOT / ".stericx/ultimate_engine/baseline_observations").glob(
                "*/stdout.jsonl"
            )
        )
    }
    seal = json.loads(
        (
            ROOT
            / (
                "docs/coordination_electronics/results/"
                "source_manifest_final_20261207.json"
            )
        ).read_text()
    )
    seal_differences = [
        p
        for p, row in seal["files"].items()
        if not (ROOT / p).is_file() or sha(ROOT / p) != row["sha256"]
    ]
    commands = {
        key: command(argv)
        for key, argv in {
            "rustc": ["rustc", "-Vv"],
            "cargo": ["cargo", "-V"],
            "toolchains": ["rustup", "toolchain", "list"],
            "targets": ["rustup", "target", "list", "--installed"],
            "cpu": ["lscpu"],
            "status": ["git", "status", "--short"],
            "production_dependencies": [
                "cargo",
                "metadata",
                "--locked",
                "--offline",
                "--format-version",
                "1",
            ],
            "python_dependencies": [
                "cargo",
                "metadata",
                "--manifest-path",
                "python/Cargo.toml",
                "--locked",
                "--offline",
                "--format-version",
                "1",
            ],
            "followup_diff": ["git", "diff", "2b568c63", head, "--", "src", "python"],
        }.items()
    }
    result = dict(
        created_utc=datetime.now(UTC).isoformat(),
        commit=head,
        platform=platform.platform(),
        tracked_files=len(paths),
        files=files,
        historical=historical,
        commands=commands,
        historical_seal_differences=seal_differences,
        source_archive=dict(
            path=str(LOCAL / "source.tar"), sha256=sha(LOCAL / "source.tar")
        ),
        tracked_index_sha256=sha(LOCAL / "tracked_index.z"),
        unrelated_untracked={
            str(p.relative_to(ROOT)): sha(p)
            for p in sorted((ROOT / "docs/media").rglob("*"))
            if p.is_file()
        },
    )
    for name, value in [("baseline_manifest.json", result), ("baseline_api.json", api)]:
        with (DOC / "results" / name).open("x") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
    print(
        json.dumps(
            dict(
                commit=head,
                tracked_files=len(paths),
                historical_lanes=len(historical),
                api_declarations=len(api),
                seal_differences=seal_differences,
            )
        )
    )


if __name__ == "__main__":
    main()

"""Inventory installed public Python dependencies without importing their code."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = []
    for dist in importlib.metadata.distributions():
        name = dist.metadata["Name"]
        if name.lower().replace("_", "-") in {"stericx", "stericx-tools"}:
            continue  # Local product identity is never sent to an advisory service.
        files = []
        for entry in dist.files or []:
            if any(
                marker in entry.name.lower()
                for marker in ("license", "licence", "copying", "notice")
            ):
                path = Path(dist.locate_file(entry))
                if path.is_file():
                    data = path.read_bytes()
                    files.append(
                        dict(
                            path=str(entry),
                            bytes=len(data),
                            sha256=hashlib.sha256(data).hexdigest(),
                        )
                    )
        rows.append(
            dict(
                name=name,
                version=dist.version,
                license_expression=dist.metadata.get("License-Expression"),
                license_metadata=dist.metadata.get("License"),
                license_classifiers=[
                    c
                    for c in dist.metadata.get_all("Classifier", [])
                    if c.startswith("License ::")
                ],
                license_files=files,
            )
        )
    rows.sort(key=lambda row: row["name"].lower())
    with args.output.open("x") as stream:
        json.dump(
            dict(python=sys.version, prefix=sys.prefix, packages=rows), stream, indent=2
        )
        stream.write("\n")
    with args.output.with_suffix(".requirements.txt").open("x") as stream:
        stream.writelines(f"{r['name']}=={r['version']}\n" for r in rows)
    print(json.dumps(dict(packages=len(rows), output=str(args.output))))


if __name__ == "__main__":
    main()

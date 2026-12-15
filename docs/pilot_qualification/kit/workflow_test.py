"""Ordered failure recovery, replay integrity and CLI convention controls."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from synthetic_inputs import free_request

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cli", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if not __debug__:
        raise SystemExit("Run without Python optimization flags")
    out = args.output
    out.mkdir()
    q = free_request()
    sample = out / "sample.xyz"
    sample.write_text(q["xyz"])
    cmd = [
        str(args.cli.resolve()),
        "descriptors",
        str(sample),
        "--donor-index",
        "0",
        "--reference-index",
        "1",
        "--format",
        "json",
    ]
    observations = []
    for options in [[], ["--center-distance", "2.28"], ["--center-distance", "2.1"]]:
        rows = json.loads(subprocess.check_output([*cmd, *options]))
        observations.append(rows[0]["percent_buried_volume"])
    assert observations[0] == observations[1] and observations[2] != observations[0]
    bad = dict(q, config=dict(q["config"], density=1e-30))
    cert = dict(
        q,
        certified=dict(absolute_tolerance=1e-8, max_cells=4),
        profile_radii=[3.5, 3.5],
    )
    input_file = out / "mixed.jsonl"
    input_file.write_text(
        "\n".join(
            [json.dumps(q), "bad", json.dumps(bad), json.dumps(cert), json.dumps(q)]
        )
        + "\n"
    )

    def execute(name, options, expected):
        dst = out / name
        proc = subprocess.run(
            [
                sys.executable,
                str(HERE / "benchmark.py"),
                str(input_file),
                str(dst),
                *options,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == expected, proc.stderr
        return json.loads((dst / "report.json").read_text())

    a = execute("a", [], 3)
    assert a["counts"] == dict(ok=2, error=2, unmet_tolerance=1)
    b = execute("b", ["--against", str(out / "a"), "--threads", "2", "--batch", "1"], 3)
    assert b["differences"] == 0 and b["counts"] == a["counts"]
    # Deliberately wrong independent candidate, with consistent serialization digest.
    target = out / "b/results.jsonl"
    lines = target.read_text().splitlines()
    row = json.loads(lines[0])
    row["result"]["features"]["steric.L"]["value"] += 1
    lines[0] = json.dumps(row)
    target.write_text("\n".join(lines) + "\n")
    b["output_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    (out / "b/report.json").write_text(json.dumps(b))
    c = execute("c", ["--against", str(out / "b")], 3)
    assert c["differences"] == 1 and c["first_differences"] == [1]
    target.write_bytes(b"")
    assert not execute("corrupt", ["--against", str(out / "b")], 1)["complete"]
    print(
        json.dumps(
            dict(
                cli_percent_default_228_21=observations,
                counts=a["counts"],
                replay=b["differences"],
                perturbation_detected=c["first_differences"],
                corruption_rejected=True,
            )
        )
    )


if __name__ == "__main__":
    main()

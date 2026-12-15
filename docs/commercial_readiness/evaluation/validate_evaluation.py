"""Exercise ordered recovery, limits and certificate status through the real wheel."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from synthetic_inputs import free_request, metal_request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new local validation directory")
    args = parser.parse_args()
    base = args.output.resolve()
    base.mkdir(parents=True, exist_ok=False)
    script = Path(__file__).with_name("evaluate.py")
    receipts = []

    def run(name, lines, expected, *, chunk=3, threads=1, limit=65536):
        source = base / (name + ".jsonl")
        source.write_bytes(b"".join(lines))
        destination = base / name
        argv = [
            sys.executable,
            str(script),
            str(source),
            str(destination),
            "--chunk-size",
            str(chunk),
            "--threads",
            str(threads),
            "--max-record-bytes",
            str(limit),
        ]
        process = subprocess.run(argv, capture_output=True, text=True, check=False)
        (base / (name + ".stderr")).write_text(process.stderr)
        assert process.returncode == (3 if any(s != "ok" for s in expected) else 0), (
            process.returncode,
            process.stderr,
        )
        report = json.loads((destination / "report.json").read_text())
        output = (destination / "results.jsonl").read_bytes()
        rows = [json.loads(line) for line in output.splitlines()]
        assert [row["status"] for row in rows] == expected
        assert [row["record_index"] for row in rows] == list(range(1, len(rows) + 1))
        assert report["complete"] and report["records_written"] == len(expected)
        assert (
            report["consumed_input_sha256"]
            == hashlib.sha256(source.read_bytes()).hexdigest()
        )
        assert report["written_output_sha256"] == hashlib.sha256(output).hexdigest()
        assert report["failed_records"] == expected.count("error")
        assert report["unmet_tolerance_records"] == expected.count("unmet_tolerance")
        receipts.append(dict(name=name, argv=argv, report=report))
        return rows

    def line(value):
        return (json.dumps(value) + "\n").encode()

    valid = free_request()
    bad_schema = {**valid, "unknown_option": 1}
    bad_geometry = {**valid, "xyz": "999999999999999999999\nshort\n"}
    empty_identity = {**valid, "identity": ""}
    cases = [
        line(valid),
        b"not json\n",
        line(bad_schema),
        line(metal_request()),
        line(bad_geometry),
        line(empty_identity),
        line(valid),
    ]
    status = ["ok", "error", "error", "ok", "error", "error", "ok"]
    a = run("mixed_t1", cases, status, chunk=7)
    b = run("mixed_t2", cases, status, chunk=2, threads=2)
    assert a == b  # Same semantics/order despite fallback, chunking and threads.
    assert a[0]["result"] == a[-1]["result"]
    assert a[2]["error"]["kind"] == "input_or_execution_setup"
    assert a[4]["error"]["kind"] == "engine"
    run("empty", [], [])
    # Decoders differ in recursion limits. A rejected line must not lose the next.
    deep = b'{"a":' + b"[" * 4000 + b"]" * 4000 + b"}\n"
    duplicate = line(valid).replace(b'"density":', b'"density": 1.0, "density":')
    rows = run(
        "nested_and_duplicate",
        [deep, duplicate, line(valid)],
        ["error", "error", "ok"],
    )
    assert rows[1]["error"]["message"] == "duplicate JSON object key"
    assert rows[2]["result"] == a[0]["result"]
    run(
        "oversized_then_valid",
        [b"x" * 10000 + b"\n", line(valid)],
        ["error", "ok"],
        limit=4096,
    )
    run("invalid_utf8_then_valid", [b"\xff\n", line(valid)], ["error", "ok"])
    run(
        "nonfinite",
        [line({**valid, "config": {**valid["config"], "density": float("nan")}})],
        ["error"],
    )
    certified = copy.deepcopy(valid)
    certified["certified"] = dict(absolute_tolerance=1e-8, max_cells=4)
    certified["profile_radii"] = [3.5, 3.5]
    row = run("unmet", [line(certified)], ["unmet_tolerance"])[0]
    assert not row["result"]["certified"]["target_met"]
    assert row["result"]["radius_profile"]["entries"][1]["reused_from_index"] == 0
    certified["profile_radii"] = [-1.0, 3.5]
    row = run("invalid_profile_radius", [line(certified)], ["error"])[0]
    assert row["error"]["kind"] == "radius_profile"
    result = dict(
        all_passed=True,
        controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        evaluator_sha256=hashlib.sha256(script.read_bytes()).hexdigest(),
        fixtures_sha256=hashlib.sha256(
            Path(__file__).with_name("synthetic_inputs.py").read_bytes()
        ).hexdigest(),
        cases=receipts,
    )
    path = base / "validation_report.json"
    with path.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(dict(all_passed=True, cases=len(receipts))))


if __name__ == "__main__":
    main()

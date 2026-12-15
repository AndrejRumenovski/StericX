"""Evaluate local FeatureRequest JSONL through StericX without network access.

This is an evaluation adapter, not another descriptor implementation. It keeps
bounded chunks, ordered outcomes, explicit failures and a local resource report.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import stericx


def reject_constant(value):
    raise ValueError(f"nonfinite JSON constant: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def records(stream, maximum_bytes, digest):
    """Bound each readline, draining an oversized record before continuing."""
    index = 0
    while line := stream.readline(maximum_bytes + 1):
        index += 1
        digest.update(line)
        if len(line) > maximum_bytes:
            while not line.endswith(b"\n"):
                line = stream.readline(maximum_bytes + 1)
                digest.update(line)
                if not line:
                    break
            yield index, None, "record exceeds maximum input bytes"
            continue
        try:
            value = json.loads(
                line, parse_constant=reject_constant, object_pairs_hook=unique_object
            )
            if not isinstance(value, dict):
                raise ValueError("each line must be a FeatureRequest object")
            yield index, value, None
        except (ValueError, RecursionError) as error:
            yield index, None, str(error)


def calculate(chunk, threads):
    inputs = [request for _, request, error in chunk if error is None]
    if inputs:
        try:
            results = stericx.molecular_features(inputs, threads=threads)
        except (stericx.InputError, RecursionError):
            # Deserialization is batch-level in the current native API. Preserve
            # all good rows if a dictionary has a bad schema/nonfinite number.
            results = []
            for request in inputs:
                try:
                    results.extend(
                        stericx.molecular_features([request], threads=threads)
                    )
                except (stericx.InputError, RecursionError) as error:
                    results.append({"SchemaError": str(error)})
        if len(results) != len(inputs):
            raise RuntimeError("native result count differs from input count")
    else:
        results = []
    iterator = iter(results)
    for index, request, error in chunk:
        row = dict(record_index=index, identity=None, status="error")
        if error is not None:
            row["error"] = dict(kind="input_record", message=error)
        else:
            identity = request.get("identity")
            row["identity"] = identity if isinstance(identity, str) else None
            result = next(iterator)
            if "SchemaError" in result:
                row["error"] = dict(
                    kind="input_or_execution_setup", message=result["SchemaError"]
                )
            elif "Err" in result:
                row["error"] = dict(kind="engine", message=result["Err"])
            elif "Ok" in result:
                value = result["Ok"]
                row.update(status="ok", result=value)
                # A valid enclosure can fail the caller's requested tolerance.
                certificate = value.get("certified")
                profile = value.get("radius_profile")
                if profile and any(
                    entry["error"] is not None for entry in profile["entries"]
                ):
                    row["status"] = "error"
                    row["error"] = dict(
                        kind="radius_profile",
                        message="radius calculation failed; see result entries",
                    )
                elif (certificate and not certificate["target_met"]) or (
                    profile and not profile["all_targets_met"]
                ):
                    row["status"] = "unmet_tolerance"
            else:
                raise RuntimeError("unexpected native result envelope")
        yield row


def peak_rss_bytes():
    try:
        import resource
    except ImportError:
        return None
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == "darwin" else value * 1024


def current_rss_bytes():
    """Linux resident-memory sample; absent on unsupported platforms."""
    if sys.platform != "linux":
        return None
    try:
        with Path("/proc/self/status").open() as stream:
            for line in stream:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path, help="one FeatureRequest JSON object per line"
    )
    parser.add_argument("output", type=Path, help="new local report directory")
    parser.add_argument("--chunk-size", type=int, default=128)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--max-record-bytes", type=int, default=16 * 1024 * 1024)
    args = parser.parse_args()
    if min(args.chunk_size, args.threads, args.max_record_bytes) <= 0:
        parser.error("chunk size, threads and maximum record bytes must be positive")
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    cpu_started = time.process_time()
    report = dict(
        report_schema_version=1,
        complete=False,
        started_utc=datetime.now(UTC).isoformat(),
        input_path=str(args.input.resolve()),
        stericx_version=stericx.__version__,
        python=sys.version,
        platform=platform.platform(),
        machine=platform.machine(),
        logical_cpus=os.cpu_count(),
        cpu_affinity=sorted(os.sched_getaffinity(0))
        if hasattr(os, "sched_getaffinity")
        else None,
        settings=dict(
            threads=args.threads,
            chunk_size=args.chunk_size,
            max_record_bytes=args.max_record_bytes,
            scientific_settings="explicit in each input request and successful result",
        ),
        records_written=0,
        ok_records=0,
        failed_records=0,
        unmet_tolerance_records=0,
        unique_molecules=None,
        uniqueness_note="record counts are calculations; no molecular deduplication",
        chunk_count=0,
        memory_samples=[],
        engine_and_transport_wall_seconds=0.0,
        serialization_and_write_wall_seconds=0.0,
        chunk_engine_latency_min_seconds=None,
        chunk_engine_latency_max_seconds=None,
        controller_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        native_sha256=hashlib.sha256(
            Path(stericx._native.__file__).read_bytes()
        ).hexdigest(),
    )
    write_json(args.output / "started.json", report)
    digest, output_digest = hashlib.sha256(), hashlib.sha256()

    def process(chunk, output):
        stage = time.perf_counter()
        rows = list(calculate(chunk, args.threads))
        duration = time.perf_counter() - stage
        report["engine_and_transport_wall_seconds"] += duration
        report["chunk_count"] += 1
        for key, fn in [("min", min), ("max", max)]:
            name = f"chunk_engine_latency_{key}_seconds"
            report[name] = (
                duration if report[name] is None else fn(report[name], duration)
            )
        stage = time.perf_counter()
        for row in rows:
            data = (
                json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n"
            ).encode()
            output.write(data)
            output_digest.update(data)
            report["records_written"] += 1
            report[
                {
                    "ok": "ok_records",
                    "error": "failed_records",
                    "unmet_tolerance": "unmet_tolerance_records",
                }[row["status"]]
            ] += 1
        output.flush()
        report["serialization_and_write_wall_seconds"] += time.perf_counter() - stage
        # At most 32 logarithmically spaced samples; never a growing per-record log.
        count = report["chunk_count"]
        if count & (count - 1) == 0 and len(report["memory_samples"]) < 32:
            report["memory_samples"].append(
                dict(
                    records_written=report["records_written"],
                    current_rss_bytes=current_rss_bytes(),
                    peak_rss_bytes=peak_rss_bytes(),
                )
            )

    try:
        with (
            args.input.open("rb") as source,
            (args.output / "results.jsonl").open("xb", buffering=1024 * 1024) as output,
        ):
            chunk = []
            for record in records(source, args.max_record_bytes, digest):
                chunk.append(record)
                if len(chunk) == args.chunk_size:
                    process(chunk, output)
                    chunk.clear()
            if chunk:
                process(chunk, output)
        report["complete"] = True
    finally:
        wall = time.perf_counter() - started
        report.update(
            wall_seconds=wall,
            process_cpu_seconds=time.process_time() - cpu_started,
            peak_rss_bytes=peak_rss_bytes(),
            final_current_rss_bytes=current_rss_bytes(),
            records_per_second=report["records_written"] / wall,
            consumed_input_sha256=digest.hexdigest(),
            written_output_sha256=output_digest.hexdigest(),
            chunk_engine_latency_mean_seconds=(
                report["engine_and_transport_wall_seconds"] / report["chunk_count"]
                if report["chunk_count"]
                else None
            ),
            timing_scope=(
                "warm import; includes local input/output and API transport; no fsync"
            ),
        )
        write_json(args.output / "report.json", report)
    print(json.dumps(report, indent=2))
    return 3 if report["failed_records"] or report["unmet_tolerance_records"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

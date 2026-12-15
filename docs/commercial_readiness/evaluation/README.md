# Local StericX evaluation

Run descriptors on local files without uploading structures, creating an account
or contacting a service. This directory contains an evaluation adapter and six
executable examples. All descriptor algorithms run in the installed native
StericX wheel. The [December 15 qualification](../../pilot_qualification/FINAL_REPORT.md)
covers local Linux x86-64 use. The restricted evaluation archive remains
uncleared for external distribution.

## Install and run

Use the normal production wheel built from `python/` with
`maturin build --release --locked`. Its build receipt, checksums and exact contents
must accompany any local package. Install that wheel into a fresh environment:

```sh
python3 -m venv evaluation_env
evaluation_env/bin/python -m pip install --no-index --no-deps /path/to/stericx.whl
evaluation_env/bin/python docs/commercial_readiness/evaluation/examples.py example_output
evaluation_env/bin/python docs/commercial_readiness/evaluation/synthetic_inputs.py inputs.jsonl --calculations 100
evaluation_env/bin/python docs/commercial_readiness/evaluation/evaluate.py inputs.jsonl evaluation_report --chunk-size 128 --threads 2
evaluation_env/bin/python docs/commercial_readiness/evaluation/validate_evaluation.py validation_output
```

Replace the wheel path with the actual compatible local filename. The commands
above use Linux virtual-environment paths; current campaign runtime validation is
on Linux. A normal installed wheel requires no Rust compiler, NumPy, RDKit, Pandas
or quantum solver to run these examples. Installing/building tools and missing
dependencies is a separate preparation step; an offline source build needs its
dependency cache. Removing the evaluation virtual environment and chosen report
directories uninstalls this isolated workflow; no system service is installed.

`examples.py` executes and checks: one molecule; an ordered file batch including
an unreadable file; explicit metal-centered geometry/distances/angles; two-state
ensemble statistics with supplied weights; electronic extraction from a saved
external calculation; and a feature matrix with named columns and units. It
writes a complete `examples.json` and an `electronic_request.json` suitable for
the integrated Rust example. The tests assert properties instead of merely
printing plausible values. No prediction model is trained.

## Inputs and scientific configuration

`evaluate.py` accepts one complete `FeatureRequest` JSON object per line, as
documented in [API_CONTRACT.md](../API_CONTRACT.md). Each record explicitly names
the source XYZ, identity/provenance, free or metal frame, volume configuration,
certification/radius requirements and optional electronic artifacts. Coordinates
and indices use Å and zero-based source order. Settings and units are retained in
every successful output. Hashes bind electronic artifacts to exact XYZ bytes.

Use your own local requests in place of `inputs.jsonl`. Do not include electronic
results from an incompatible geometry, atom order or molecular identity. Keep
method/basis/ECP/solvent/spin provenance when constructing feature matrices;
independent extraction batches allow heterogeneous methods, but that does not
make their columns scientifically interchangeable.

`synthetic_inputs.py` cycles through **five original coordinate strings** with
4, 16, 64, 128 and 5 atoms. The fifth is a hypothetical square-planar metal
mapping. These assemblies exercise code and size variation, not molecular
stability, representative customer chemistry or a unique-molecule library.
The manifest records the exact calculation count, distinct source strings,
settings, hash and generator identity. Repeated requests remain repeated
calculations; no deduplication or inflated unique-molecule count is performed.

The PH3 example uses original idealized coordinates and a real, locally generated
PySCF 2.15.1 PBE/STO-3G fixed-geometry calculation. It is a small parser example,
not an optimized minimum, a high-accuracy reference or a measured property.
`data/PROVENANCE.json` binds its files and preparation receipt. PySCF is external
software and is not included or required for replay. This example does not claim
that StericX calculates electronic structure.

## Output, failures and memory

The output directory must not already exist. It contains:

- `started.json`: environment, settings, source/module hashes and initial status.
- `results.jsonl`: one ordered outcome per input line, including blank/malformed
  records. `record_index` is the positional key; molecular labels may repeat.
- `report.json`: completion status, record/failure/unmet-tolerance counts,
  input/output hashes, wall/CPU time, peak process RSS where available, throughput
  and API/chunk/write timing. Records are calculations; unique molecules are not
  inferred from labels.
  Linux current-RSS samples are stored at logarithmically spaced chunk counts
  (at most 32 samples), plus a final sample. They are observations, not a proven
  heap bound; kernel RSS counters and process high-water values can differ.

Exit 0 means complete processing with no failed/unmet records; exit 3 means
processing completed with explicit failed records or unmet tolerances. Fatal
I/O/internal errors use the normal Python error exit and preserve a report where
possible. `complete: true` means the input was exhausted, not that every record
was scientifically successful. Check the counts and every required output field.

The adapter processes at most `chunk-size` records together and limits each input
line to `max-record-bytes` (default 16 MiB). It drains an oversized line before
continuing, preserving subsequent input positions. The native API still needs
memory for each active request/result; these limits are not an OS sandbox or a
bound on every caller-selected numerical budget. Output is streamed and flushed
per chunk, without fsync. An interrupted run may leave a valid JSONL prefix;
there is no automatic resume/deduplication or transactional multi-file guarantee.

Malformed schema in one request can reject a native batch before calculation.
The adapter retries that chunk record by record to retain valid requests. Error
categories distinguish input-record, native input/setup, engine and profile
failures, preserving original messages. They do not invent a finer taxonomy than
the underlying API provides. `unmet_tolerance` retains best justified bounds; a
profile's failed radius remains an explicit error. Missing electronic properties
stay null/absent with provenance, never an imputed zero.

Timing includes local input parsing, Python/native transport, result creation and
serialization/writing after imports. A parent process timer is needed for cold
startup. RSS is a process high-water mark, not live heap or allocation traffic.
Min/mean/max chunk latency is not a per-molecule latency distribution. Synthetic
throughput is not a guaranteed customer speed or a controlled competitor ratio.

## Verification, privacy and licensing

`validate_evaluation.py` checks [nine workflows](../../pilot_qualification/results/json_recovery.json)
against the installed wheel. These cover malformed schemas, geometry errors,
duplicate identities, ordering across threads and chunks, empty input, oversized
or invalid UTF-8 lines, nonfinite values, duplicate certified radii and explicit
unmet or error status. The reader also rejects duplicate JSON keys and
isolates nesting failures so that the next valid record can still run.
It uses fresh local directories and refuses to replace old validation evidence.

No evaluation code opens a network connection. Reports and results may contain
source paths, coordinates and electronic properties. Keep the output directory
under appropriate local access/retention controls; no account or hosted report
is needed. Import the existing project licenses and dependency notices with any
candidate wheel; fixture provenance does not relicense external tools.
Imported research datasets, benchmark archives and unrelated media are excluded.
See [LICENSE_AUDIT.md](../LICENSE_AUDIT.md) before considering any external use.

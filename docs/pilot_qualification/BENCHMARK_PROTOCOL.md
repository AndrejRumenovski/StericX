# Customer-run comparison protocol

Use the local verified kit and a private working directory. Agree on metrics before examining results. Commands assume the kit directory and the interpreter variable from INSTALL.md. The generator makes five original archetypes. Replace its output with one complete FeatureRequest per line locally. Preserve coordinates, record order and duplicates. Save a separate mapping from record index to customer ID.

~~~sh
$PY synthetic_inputs.py local.jsonl --calculations 100
$PY benchmark.py local.jsonl reference-run --threads 1 --batch 32
$PY benchmark.py local.jsonl repeated --threads 2 --batch 32 --against reference-run
$PY table.py repeated/results.jsonl features.csv
~~~

Each result includes status, row index, features and settings where available. Exit 0 requires a nonempty all-ok run with no comparison differences. Exit 3 flags empty, failed, unmet or differing results. Other failures require inspection of started.json and report.json. Require complete=true. A bad reference hash or length invalidates comparison. Exact replay compares parsed scientific structures except timing keys, retaining status and order. Use [workflow controls](results/workflow.json) to verify corruption detection. Compare the settings and original input digest too.

**Scope of timing.** Report.json measures post-import local input, JSON decoding, API, output and optional comparison, without fsync. It records CPU time, elapsed time, peak process RSS, throughput, hardware, affinity and worker settings, hashes and API batch p50/p95/p99 upper bucket edges (1% logarithmic buckets, 1 µs floor). Batch latency includes transport, the final short batch and record fallback. Use batch 1 for single-record latency. Measure cold start and full upstream/downstream pipeline separately. Benchmark repeated runs without --against for speed, verify outputs separately. Do not compare a timed reference read with an unverified write-only run.

Default guards are 1 MiB/line, 1,024 atoms, nominal 8R³/density ≤1,000,000, up to 64 profile entries and (1+entries)×max_cells ≤262,144. Options --record-bytes, --atoms, --grid-limit and --cells are adjustable. Raw batch cap 256 MiB. Guard values do not bound decoded, native or output memory. Enforce host quotas externally. Do not silently downsample or reduce scientific precision.

## Optional installed references

~~~sh
$REFPY reference.py local.jsonl reference-run comparison.jsonl --tolerance-pp 0.001
~~~

REFPY is a separate approved interpreter with Morfeus, DBSTEP, NumPy and SciPy. No downloads by the harness. [Local test](results/comparisons.json) used morfeus-ml 0.8.0 and DBSTEP 2.2.0. The tolerance shown is a provisional example in percentage points. Run one worker for each, fixed BLAS limits, one explicit frame, same successful XYZ order, selected atoms, H mask, tabulated f32 radii and scale, metal or virtual center, source axes, radius and volumetric density. Only the total grid percentage is compared. An origin dummy is excluded. Morfeus uses its filled projection grid. DBSTEP occupied uses the same Morfeus nodes. The native lattice uses f32, the reference transformations and lattice use wider arithmetic. Node ties and alignment rounding remain possible differences. Shared output axes and selection do not independently validate those choices. Reject unsupported labels and mismatched definitions. No raw DBSTEP default alignment or full-program timing claim.

Report all residuals, rejected rows, reference versions and missing data. Treat this as an untimed occupancy comparison. For an independent kernel study time prepared points/atoms and identical occupancy outputs only. For full workflows include the same reads, frame construction, regions, aggregation and persistence on both sides. Do not divide native full-feature runtime by an occupancy-only time. Keep cold/warm data separate. Require preflight equality or agreed tolerances, fixed hardware and CPU mapping, balanced alternating repetitions, median/range/MAD and peak memory for the entire process tree. Report failures and decline ratios when settings or outputs differ.

The standalone runner is diagnostic only. Controlled repository timing requires the unchanged [admission controller](../ultimate_engine/host_activity.py), including 10-second preflight with ≤0.15 busy cores and ≤0.05 I/O-wait cores and the original postflight and evidence checks. [Current attempt](results/comparisons.json) exceeded both at 0.274 and 0.107. Timing deferred with zero samples. No processes were paused. [Historical matched results](../commercial_readiness/INDUSTRIAL_BENCHMARKS.md) are workload-specific context. No universal multiplier applies.

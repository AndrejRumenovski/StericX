# Industrial workload and performance evidence

Historical controlled results remain intact: **34,106.1 files/s** for the specified
six-thread legacy workload, **110.67×** matched Morfeus workflow ratio and **99.99×**
matched DBSTEP occupancy-kernel workflow ratio. These are separate workload-specific
results, not universal guarantees or a current customer benchmark. The original
electronic extraction rates are 62,196.7 free-ligand and 19,175.3 metal-complex
requests/s. [BASELINE.md](BASELINE.md) binds their source, configurations and receipts.
Fresh replay after security patches preserves all 128,021 historical outputs.

## New measurements and scope

The [sequential controller](industrial_measure.py) uses an AMD Ryzen 5 5600G
(six physical cores/twelve logical CPUs), Linux x86-64, release Rust builds and
the installed production Python wheel. Exact CPU/OS/affinity, binary/controller
hashes, commands and all samples are in [industrial.json](results/performance/industrial.json).
No unrelated process was paused. The unchanged host gate requires at most 0.15
busy core-equivalents and 0.05 I/O-wait core-equivalents. Both endpoints failed.
**All new timings below are ordinary-host diagnostics.** No new controlled
competitor speed claim follows from them.

All timing samples are retained, three per configuration; median/MAD/range are
reported in the receipt. Allocation and Callgrind measurements use separate
instrumented runs. Native timings exclude request decoding, setup/warmup and final
JSON output. Whole Python processes include interpreter startup in their outer
resource receipt; the evaluation report starts after imports. File caches are
warmed; no device-cache flush or cold-storage benchmark is claimed.

The main end-to-end workload cycles through **five original synthetic coordinate
strings**, with 4, 16, 64, 128 and 5 atoms. The fifth has explicit hypothetical
square-planar Pd coordination. R=3.5 Å, density=0.01 Å³/point, scale=1.17,
virtual center=2.28 Å, hydrogen exclusion and complete requests are explicit in
the generator. These are geometric test assemblies, not validated stable molecules
or industrial customer structures. Input manifests distinguish calculations from
distinct source strings. No research dataset enters the local evaluation bundle.

## Bounded Python workflow

The baseline evaluator uses 128-record chunks, full feature JSONL output and
input/output hashing. It calculates and retains explicit errors; it does not
discard malformed records. These measurements precede the accepted output-buffer
change described below.

| Calculations | Threads | Median seconds | Calculations/s | Median process peak MiB |
|---|---:|---:|---:|---:|
| 100 | 1 | 0.0413 | 2,418.7 | 29.64 |
| 1,000 | 1 | 0.3089 | 3,237.7 | 32.36 |
| 10,000 | 1 | 3.0068 | 3,325.8 | 32.20 |
| 100,000 | 1 | 33.2958 | 3,003.4 | 32.59 |
| 10,000 | 2 | 2.9263 | 3,417.3 | 33.33 |
| 10,000 | 6 | 2.4354 | 4,106.1 | 37.08 |

Every repeated output hash matches, including all three thread settings at
10,000 records. The three 100,000-record elapsed times range from 31.76 to
39.09 s; disk/host variation is visible, not trimmed. At 16,384/32,768/65,536
records, current RSS remains around 33 MiB in two runs and dips in the third;
there is no monotonic per-record memory growth in these observations. Current
RSS and `getrusage` high-water counters can differ and do not measure live heap.
The implementation retains bounded chunks and at most 32 memory samples, while
large single inputs and numerical cell budgets still require caller limits.

## Native stages and million-calculation batches

| Warm native workload | Calculations per sample | Threads | Median seconds | Calculations/s |
|---|---:|---:|---:|---:|
| XYZ parsing, 128 atoms | 100,000 | 1 | 2.0914 | 47,816.0 |
| Canonical electronic-export validation/copy, idealized PH3 | 100,000 | 1 | 0.0526 | 1,901,295.8 |
| Integrated geometry, four-atom assembly | 10,000 | 1 | 0.1802 | 55,502.6 |
| Integrated geometry, 128-atom assembly | 10,000 | 1 | 1.8594 | 5,378.1 |
| Integrated geometry plus saved PH3 electronic export | 10,000 | 1 | 0.1958 | 51,067.6 |
| Explicit metal-complex geometry | 10,000 | 1 | 0.2426 | 41,216.1 |
| Aggregation of two identical feature rows | 100,000 | 1 | 1.7331 | 57,700.9 |
| Certified regional integration, absolute target 0.5 Å³, 12,000 cells | 100 | 1 | 0.4206 | 237.8 |
| Repeated four-atom geometry, batches of 32 | 1,000,000 | 1 | 19.3821 | 51,594.0 |
| Same | 1,000,000 | 2 | 10.4818 | 95,403.0 |
| Same | 1,000,000 | 6 | 5.7000 | 175,439.6 |

The million-record lane is **one repeated geometry**, not a million unique
molecules. The aggregation lane is a machinery benchmark with two identical
rows, not independent conformer sampling. Canonical export validation/copy is
not text parsing, electronic feature calculation or a quantum job; its very high
rate cannot be compared with the historical xTB extraction workload. Integrated
electronic extraction includes more work. Certificate timing is not a claim that
every input meets every target; inspect returned status separately.

Separate [advanced checks](results/performance/advanced.json) evaluate 100 repeated
requests with six radii (five unique), 1,000 distinct synthetic conformations and
an interrupted stream. All scientific fields of the repeated radius requests
match exactly after excluding only elapsed/preparation timing. Some radius targets
remain unmet and their bounds/status are preserved. The 1,000-conformer arithmetic
mean matches an independent Python reduction. A SIGINT run preserves an ordered,
parseable prefix and an incomplete report; this is not a power-loss, SIGKILL or
automatic-resume guarantee. Later buffered checks repeat these assertions.

## Allocation and profiling findings

Per-calculation allocation counts/requested bytes from the separate instrumented
build are: 128-atom XYZ 385/13,568; four-atom integrated geometry 119/9,909;
128-atom geometry 491/47,881; PH3 combined 211/16,368; metal geometry 216/16,263;
two-row aggregation 361/32,310; certified four-atom integration 6,716/1,076,045.
Reallocations are reported separately in the receipt. Requested traffic is not
peak live memory; process peak requested bytes include setup. No failed allocation
is observed in these samples. Memory-allocation exhaustion is not proven impossible.

Callgrind records modeled instruction counts, including process startup/setup:

- [128-atom geometry flamegraph](results/performance/profile_geometry.svg).
- [Combined PH3 extraction flamegraph](results/performance/profile_combined.svg).
- [Certified integration flamegraph](results/performance/profile_certified.svg).
- [Feature aggregation flamegraph](results/performance/profile_aggregation.svg).

The raw Callgrind files and exact self-cost decomposition are retained. Occupancy
dominates the large-geometry instruction profile, certified region measure/refine
work dominates certification, and map/statistics work is visible in aggregation.
Widths are neither measured CPU time nor hardware cache/cycle counters. Hardware
events were unavailable (`perf_event_paranoid=4`); no cycles, IPC or bandwidth are
invented. No unsafe code or new kernel approximation was introduced.

The [Python profile](results/performance/profile_python_profile.txt) attributes
1.132 of 3.079 instrumented seconds to the native call, 0.936 to buffered writes,
and substantial time to JSON encoding/decoding. The native-call bucket includes
Rust deserialization, validation, geometry, scheduling and serialization; it is
not pure kernel time. Profiled timings are diagnostic and separate from native
throughput samples. Input parsing and complete output are meaningful costs.

## Accepted optimization and preserved experiments

One isolated evaluation-adapter change increases its output buffer from the
Python default to a fixed **1 MiB**, still flushing every 128-record chunk.
The [frozen experiment](results/buffer_experiment/summary.json) retains four
alternating before/after pairs of 10,000 records with identical output hashes:

| Measure | Before | Buffered |
|---|---:|---:|
| Median wall time | 2.9831 s | 2.2440 s |
| MAD | 0.1272 s | 0.0318 s |
| Range | 2.5911–3.1260 s | 2.0293–2.2911 s |
| Median serialization/write time | 1.3301 s | 0.5073 s |
| Paired median peak RSS | 46,149,632 bytes | 46,149,632 bytes |
| Separate traced write calls | 10,003 | 82 |

The paired process peaks are higher than some standalone observations; they are
not a universal memory baseline. A fixed buffer can use roughly an additional
MiB, even if the sampled process high-water mark is unchanged. Eight adversarial
checks and the advanced checks pass after acceptance. Full rows, schema, flush
cadence and scientific algorithms are unchanged. The measured 24.8% wall reduction
is restricted to this ordinary-host experiment. Reproduction uses
`evaluation_buffer_experiment.py NEW_DIRECTORY`, defaulting to the committed
frozen baseline adapter. Both implementations and every trial remain available.

The earlier controlled optimization campaign's rejected algorithms and negative
experiments remain in [CANDIDATES.md](../ultimate_engine/CANDIDATES.md). This
campaign retains source simplification/dependency reductions, bounded streaming
and the measured output-buffer improvement. It does not rewrite validated kernels
to pursue an unsupported universal speed claim. Further transport changes require
profiling evidence and compatibility review.

## Reproduction

Build the existing `coordination_benchmark` example with
`--release --locked --offline --no-default-features` into the controller's
`industrial_target`, and separately with `--features profiling` into
`industrial_allocation_target`. `industrial_measure.py` records full commands and
hashes and refuses an existing output directory. Original synthetic requests and
the six executed examples provide input preparation; the committed receipts bind
their exact bytes. `profile_production.py` requires the recorded local Valgrind
installation; ordinary benchmarking does not. The evaluation package can measure
a user's own local library without any upload or hosted service.

## Final adapter and external text extraction recheck

[Final samples and commands](results/performance/final_adapter.json) rerun the
accepted adapter three times on 100,000 mixed synthetic requests. Median wall
time is **24.9248 s**, MAD **0.8366 s**, range **24.0883–31.3796 s**, or **4,012.1
calculations/s**. Median process peak RSS is **34,828,288 bytes** (33.21 MiB).
All three output hashes exactly equal the pre-buffer baseline. Late current-RSS
samples remain around 30–34 MiB, without observed record-count-proportional growth.
This is a final ordinary-host capacity observation, not a controlled speed ratio.

The [reprofile](results/performance/final_python_profile.txt) retains the complete
post-change call-time evidence. The first final-measurement controller completed
its evaluation samples, then failed when it treated an absent electronic payload
as a dictionary. Its failed receipt/controller/logs remain; the corrected full
run passes. Neither engine behavior nor reference values were modified.

To distinguish canonical-export copying from real text extraction, the native
parser was also measured on one historical free-ligand and one metal-complex xTB
6.4.0 artifact, 100,000 repetitions each, three samples, one thread. Medians are
**3.1821 s (31,426.0 parses/s)** and **3.8894 s (25,710.6 parses/s)** respectively.
Input hashes and identities remain local in the receipt/controller inputs. These
are single-artifact parser diagnostics, not the historical multi-input electronic
feature extraction workload; differences do not establish a performance regression
or improvement. The external solver calculation is excluded. Historical molecular
artifacts are excluded from evaluation distributions.

The unchanged matched-volume adapter was freshly built against the current
production engine and patched dependency graph. [Untimed preflight](results/performance/competitor_preflight.json)
passes all 56 geometries for native/Morfeus/DBSTEP at 1/2/4/6/12 workers: 15 runs,
840 ordered tool-result rows, each exactly matching its frozen tool-specific
reference. The historical independent occupancy admission remains the numerical
definition; preflight does not claim identical cross-tool floating-point reductions.

A separate current timing attempt stopped **before taking any sample** under
the unchanged gate: 0.3705 busy core-equivalents exceeded 0.15; I/O wait was
0.00499, below 0.05. [Admission receipt](results/performance/competitor_timing_admission.json).
No application was paused and no threshold was weakened. Therefore no fresh
controlled ratio replaces 110.67×/99.99×. `recheck_competitors.py` provides separate
build, preflight and timing phases for a future naturally quiet authorized run.

# Profiling, optimization and performance controls

Quantum geometry and response calculations dominate the new scientific workflow.
Rust descriptor extraction and model fitting occupy a much smaller part of its
cost. These stages perform different work; their timing ratio is not a claim
that StericX replaces or accelerates a quantum solver.

## Measurement scopes

`coordination_benchmark` measures warmed Rust XYZ parsing, electronic parsing,
geometry, combined extraction, certified integration, ensemble aggregation and
32-item batches separately. Inner timers exclude request JSON decoding, process
startup and final JSON encoding. Combined extraction includes validation and
feature construction. Geometry timing includes XYZ parsing and request validation.
Certified mode includes the ordinary descriptors plus certified total/regional
feature extraction, with no radius-profile loop; it is not an isolated integration
kernel timer. The certified workload fixes a 12,000-cell budget: reported
throughput includes valid budget-limited enclosures and does not imply that every
0.5 Å³ target is achieved. The separate 200,000-cell scientific validation reaches
all requested targets in 44 requests.

The Python timer includes the public dictionary/JSON input transport, native
call, returned JSON and Python objects. It is therefore a full interface workload,
not a pure GIL-crossing measurement. Allocation counters count requested bytes
and allocator calls; they are not RSS or resident memory bandwidth. `/usr/bin/time`
and wait4 provide process resource measurements. Earlier `common.run` peak RSS
is the cumulative child-process high-water mark of that controller, labeled as
such. Concurrent-job child CPU differences overlap and are not exclusive costs.

Historical 34,296.4 files/s, 107.49× and 117.47× Morfeus ratios remain contextual
references. They are not repeated as new results. Independent Morfeus/DBSTEP
science comparisons use matched radii, coordinates and axes; the additional common-lattice comparison below uses DBSTEP's occupancy kernel
with shared points, not its default public grid/workflow.

## Profile evidence and accepted change

Hardware perf events remain inaccessible (`perf_event_paranoid=4`); the rejected
probe is retained. No CPU cycles, IPC or memory bandwidth is reported. Valgrind
Callgrind provides **modeled instructions**, not hardware counters. Its whole
process includes startup and two geometry warmups, even in electronic mode.

Profiles show native JSON scanning/validation, reported WBO token parsing and
geometry extraction work. A single isolated change replaces per-line WBO token
vectors with borrowed token iteration. It does not alter parsing rules, atom
mapping, floating-point conversion or validated geometric kernels.

| Three warmed parser iterations | Before allocation calls | After allocation calls | Requested bytes saved |
|---|---:|---:|---:|
| Free-ligand fixture | 315 | 225 | 5,760 |
| Metal-complex fixture | 876 | 546 | 21,120 |

That is 30 calls/1,920 bytes saved per free parse and 110 calls/7,040 bytes per
metal parse. Reallocation counts are unchanged. Process peak live requested
bytes differ by one byte from path/argument setup; no peak-memory improvement
is claimed. All 80 integrated scientific rows remain exactly equal after
excluding explicitly named runtime fields. Targeted/full Rust, MSRV and Python
validation passes; corrected Memcheck reports zero errors.
It reports zero definitely/indirectly lost bytes, 304 possibly lost bytes in
thread/TLS setup and 5,143,504 still reachable; no suppression is used and no
claim of zero retained process memory is made.

Modeled electronic-workload instructions change from 129,260,793 to 127,644,917;
combined-workload instructions from 624,823,486 to 623,055,595. These include
the stated startup scope and are diagnostic. The original and final flamegraphs
and raw profiles remain available:
[electronic before](figures/profiling_baseline_electronic.svg),
[electronic after](figures/profiling_candidate_electronic.svg),
[combined before](figures/profiling_baseline_combined.svg),
[combined after](figures/profiling_candidate_combined.svg).

The accepted optimization is commit `49dedd72`. No SIMD/kernel rewrite was
justified by this evidence. The final paired parser control uses the identical
current benchmark harness and only the old WBO parser, avoiding attribution to
an unrelated earlier harness cleanup. Its first build reused an archived
same-version Cargo target and failed an import; the preserved second attempt
uses an isolated target and succeeds.

## Pipeline diagnostics under ordinary activity

| Stage | Measured scope and cost |
|---|---|
| Input preparation | Per-ligand parsing recorded separately in `preparation_profile_v1` |
| Conformer generation | 48 deterministic ETKDG states: 0.545 s summed generation wall time |
| Explicit metal placement | 0.0453 s including independent coordinate comparison; all 48 reproduced within 10⁻¹⁰ Å |
| GFN2 source single points | 51 jobs: 8.60 s summed wall, 7.25 s child CPU |
| GFN2 source optimizations | Nine jobs: 51.27 s summed wall, 50.81 s child CPU |
| Generated PdL optimization | 48 jobs: 196.89 s summed job wall, two workers; not elapsed campaign time |
| Free P(iPr)3 DFT optimization plus initial response | 1,467.03 s process wall; original response rejected |
| Refined finite-field response | 828.45 s process wall; about 1,620.65 s child CPU; 1,105,500 KiB cumulative child RSS high-water mark |
| Ni singlet PBE | 919.79 s process wall; converged |
| Ni singlet TPSSh and two triplets | 1,800.37 s concurrent batch elapsed, 9,268.14 s aggregate child CPU, 2,696,012 KiB cumulative child RSS; TPSSh singlet converges at 1,335.65 s, triplets time out |
| Pd geometry optimization | 1,800.02 s timeout; failed trajectory preserved |
| Pd source-geometry PBE single point | 70.14 s process wall; converged |
| Ni CIAH solver pilot | 600.02 s timeout; no accepted replacement |
| Primary and secondary model fitting | 902 fit/tuning/prediction/SVD timers sum to 20.51 s; excludes domain analysis and serialization |

PySCF/xTB runtimes depend on chemical species, convergence and method. Source
single points do not represent full conformer generation and optimization cost.
The generated ensembles are incomplete even though they are inexpensive.

Warmed Python throughput, ordinary activity, five repeats per configuration:

| Fixture | One item, one thread | Batch 32, one thread | Two threads | Four threads | Six threads |
|---|---:|---:|---:|---:|---:|
| Free | 623/s | 1,519/s | 1,807/s | 1,732/s | 1,753/s |
| Metal | 366/s | 664/s | 687/s | 736/s | 627/s |

These medians show that batching amortizes interface cost and extra threads do
not guarantee improvement for small jobs. Python JSON/object materialization is
substantial relative to the native inner workload. A future typed/buffer API may
help, but this campaign does not introduce an unvalidated interface rewrite.
BLAS/OpenMP limits and explicit Rust pool sizes avoid nested oversubscription.

## Controlled comparison protocol

The frozen original `16066f69` CLI and final CLI are built with the same compiler.
The existing checksummed 56-conformer and 10,000-descriptor manifests remain
unchanged. Thread counts 1/2/4/6, fixed affinity, one warmup per side and eight
alternating before/after pairs are specified before timing. No trial is removed.
Whole-process CLI timing and warmed native timing remain separate.

`controlled_benchmarks.py --preflight-only` completed 56 functional executions,
including the two legacy workloads and all native modes. All workload
fingerprints agree. Its host was busy with quantum calculations, so that run is
explicitly **not** controlled performance evidence. The script requires a
user-confirmed quiet window for controlled mode and measured quiet endpoints;
failed gates preserve their receipts. Full trial records include wall/CPU/RSS,
source/binary/input hashes, affinities and host activity. The separate fresh
timing receipt determines which performance conclusions are justified.

`summarize_performance.py` fixes a 10,000-resample, seed-20261130 paired
bootstrap before the final timing run. It resamples all eight paired trials and
reports the ratio of median times, median/MAD/range and process CPU/peak RSS.
These fixed-workload intervals are descriptive; they do not remove temporal
drift or establish campaign-level uncertainty. No trials are discarded.

## Fresh paired measurements: ordinary-load diagnostics

The completed run contains **504 executions** (28 configurations × two sides ×
one warmup plus eight measured pairs). All legacy scientific fingerprints agree.
No user-confirmed quiet window was available at measurement time. Pre/post host
activity is 0.3476/0.3186 busy-core equivalents, both above the fixed 0.15 gate.
These are **ordinary-load diagnostics**, not controlled speed records or a
replacement for the historical Morfeus ratios. Controlled timing was pending at that point; the 7 December completion below
reports the separately authorized controlled run.

Frozen-original versus final CLI, 10,000-calculation workload, whole-process scope:

| Threads | Original files/s | Final files/s | Original/final time ratio | Paired descriptive 95% interval | Final median ± MAD, ms |
|---:|---:|---:|---:|---|---|
| 1 | 6,404.3 | 6,420.3 | 1.0025 | [0.9942, 1.0127] | 1557.55 ± 3.91 |
| 2 | 12,069.3 | 12,195.1 | 1.0104 | [0.9930, 1.0226] | 820.00 ± 18.43 |
| 4 | 23,058.2 | 22,943.3 | 0.9950 | [0.9728, 1.0258] | 435.86 ± 6.83 |
| 6 | 32,609.8 | 32,908.6 | 1.0092 | [0.7282, 1.0505] | 303.87 ± 6.83 |

Every displayed legacy interval includes 1.0. This diagnostic does not detect a
clear change, but the busy host and wide six-thread interval prevent a controlled
regression guarantee. The 56-conformer workflow is even more startup-sensitive;
all corresponding trials are retained in the records.

Final warmed native workloads, one thread (per request; request decoding and
final JSON serialization excluded):

| Workload | Free requests/s | Metal requests/s | Free latency, µs | Metal latency, µs |
|---|---:|---:|---:|---:|
| XYZ parsing | 168,298.9 | 50,124.7 | 5.94 | 19.95 |
| Electronic parsing/validation | 59,975.3 | 18,623.7 | 16.67 | 53.70 |
| Geometric feature extraction | 8,377.1 | 4,732.5 | 119.37 | 211.30 |
| Combined feature extraction | 6,304.4 | 2,952.4 | 158.62 | 338.71 |
| Features with budget-limited certificates | 114.8 | 117.2 | 8710.98 | 8534.59 |
| Two-row ensemble aggregation | 23,762.7 | 7,695.3 | 42.08 | 129.95 |

The exact allocation reduction has **no clear demonstrated parser latency gain**:
free/metal before-to-after ratios are 1.0063/1.0018, with intervals
[0.9865,1.0185]/[0.9953,1.0168]. Combined extraction ratios 1.0030/1.0058 also
have intervals crossing 1.0. Untouched XYZ/certificate modes shift by about 5%,
while aggregation shifts in the opposite direction; those observations are
retained and are not attributed to WBO token removal. The accepted optimization
is justified by fewer allocations and unchanged science, not an asserted
end-to-end speedup.

Batch size 32, final native molecular rows per second:

| Threads | Free rows/s | Metal rows/s | Free process peak RSS, MiB | Metal process peak RSS, MiB |
|---:|---:|---:|---:|---:|
| 1 | 6,390.8 | 2,970.9 | 12.05 | 15.63 |
| 2 | 11,813.6 | 5,539.0 | 14.78 | 18.36 |
| 4 | 21,263.5 | 9,707.6 | 20.56 | 24.63 |
| 6 | 27,114.2 | 12,504.6 | 26.10 | 30.35 |

RSS is the median of eight per-process peaks, including startup and transport;
it is not the live bytes allocated solely inside the timed loop. One-thread
combined-workflow peaks are 10.62/12.37 MiB for free/metal fixtures. Complete
original/final wall-time lists, MAD/ranges, CPU and RSS are in
[benchmark_analysis.json](results/benchmark_analysis.json); every raw trial,
affinity, host sample and fingerprint is archived. No unfavorable trial is removed.

## Completion-audit addendum: fresh external comparison

The completion audit identified the remaining need for a fresh comparative
performance control. The historical twelve-conformer admission experiment is
reused at R=2.5/3.5/4.5 Å and density=0.01(R/3.5)³: a 32-point-side lattice,
three donor-plane orientations and matched atom/radius/center policies. This is
not a constant-density profile. **DBSTEP receives shared points through its
occupancy kernel; its default public workflow is not being timed.**

A fresh wrapper links the current production Rust crate. Every dependency
version/checksum matches the production Cargo.lock; only the wrapper package
is added. Historical finite-grid source lines are unchanged (additions only).
The exact prior gate controller is recovered from commit `69faf820`, before its
later CLI path-parameter extension; every other gate binding matches. Its
1,664,064 independent point decisions are historical evidence, not a new count.
Fresh public outputs from all three tools match their admitted tool-specific
references in twelve preflight executions and 108 timed executions. Native and
external floating-point reduction conventions remain distinct.

The first wrapper build was rejected because `generate-lockfile` upgraded
compatible dependencies. A first preflight refused the historical controller hash
mismatch. Both attempts are preserved. The corrected build uses lock-preserving
Cargo metadata resolution and an explicit package/checksum assertion. No
production code, source structure, numerical tolerance or prior gate was changed.

Below are **ordinary-load diagnostics**, eight alternating measured tool trials
plus a warmup per configuration. Pre/post activity was 0.3536/0.3625 busy cores,
so neither quiet endpoint passed. Versions are Morfeus 0.8.0, DBSTEP 2.2.0,
NumPy 2.5.4 and SciPy 1.18.1. All trials are retained.

| Scope | Workers/threads | Rust median ± MAD, ms | Morfeus median ± MAD, ms | DBSTEP-kernel workflow median ± MAD, ms | Morfeus/Rust | DBSTEP-kernel/Rust |
|---|---:|---:|---:|---:|---:|---:|
| fresh_process | 1 | 6.948 ± 0.044 | 787.603 ± 9.583 | 756.418 ± 5.582 | 113.35× | 108.86× |
| warm_workflow | 1 | 4.804 ± 0.010 | 520.402 ± 6.279 | 476.465 ± 9.740 | 108.34× | 99.19× |
| fresh_process | 6 | 3.498 ± 0.045 | 810.285 ± 12.750 | 791.158 ± 8.484 | 231.65× | 226.18× |
| warm_workflow | 6 | 1.035 ± 0.056 | 108.571 ± 7.276 | 108.637 ± 7.956 | 104.89× | 104.96× |

Each warmed sample is the median of three twelve-profile loop times; each process
also performs an untimed initial pass. Warm timers exclude interpreter/import
and pool startup, whereas fresh-process timers include them. Reported process
CPU/RSS still cover the entire process, including all passes. Peak RSS from
wait4 is a process high-water statistic and **not aggregate multiprocessing-pool
RSS**; no complete-pool memory ratio is claimed. Six-worker fresh-process ratios
are strongly affected by Python process startup and are not kernel ratios.

These results are separate from the historical 56-conformer and 1,000-calculation
ratios. They do not establish universal speed, default-API equivalence, or quiet
performance. The full external comparison record is
[external_radius_comparison.json](results/external_radius_comparison.json).
`external_radius_benchmark.py --phase timing --quiet-window-confirmed --output
<fresh-directory>` reproduces the same fixed comparison for a new quiet run;
it refuses a failed host gate. The combined native/external sequence takes about
five to seven minutes based on these diagnostics.


## Final controlled measurements: 7 December 2026

Explicit user confirmation authorized proceeding and pausing Warp/unnecessary
processes. The exact Warp GUI and two Discord GUI process identities were paused
from 19:47:04 to 19:54:31 UTC under a detached 900-second watchdog; all were
restored and independently verified at 19:54:36 UTC. The command runner, shells,
Codex and system services continued. No process was killed. Source, binary and
input bindings remained unchanged from the frozen controls.

An initial readiness sample failed on 0.1828 I/O-wait cores and is preserved.
After that activity settled, the native suite's pre/post busy-core equivalents
were 0.00899/0.01199 with I/O wait 0.00300/0.00200. The external suite measured
0.00899/0.00899 busy cores and 0.00300/0.00300 I/O wait. All four endpoints pass
the original 0.15/0.05 thresholds. These are endpoint samples, not continuous
proof that every instant was interruption-free. CPU affinities select distinct
physical cores; the recorded governor was `powersave`, with no governor change.

The native suite contains 504 executions: 448 measured trials and 56 warmups.
The external suite contains 108: 96 measured trials and twelve warmups. Every
trial passed its scientific checks, and none was removed. Previous diagnostic
runs remain unchanged. The native control compares the original engine for the
legacy workload and the isolated old WBO parser for new modes; it is not a
comparison of the original engine with electronic capabilities it did not have.

Frozen-original versus final CLI, 10,000 calculations, whole-process timing:

| Threads | Original files/s | Final files/s | Original/final time ratio | Paired descriptive 95% interval | Final median ± MAD, ms |
|---:|---:|---:|---:|---|---|
| 1 | 6,644.0 | 6,652.7 | 1.0013 | [0.9966, 1.0055] | 1503.15 ± 3.28 |
| 2 | 12,682.6 | 12,667.2 | 0.9988 | [0.9768, 1.0092] | 789.44 ± 7.22 |
| 4 | 24,136.5 | 24,070.7 | 0.9973 | [0.9811, 1.0122] | 415.44 ± 4.62 |
| 6 | 33,835.0 | 34,106.1 | 1.0080 | [0.9803, 1.0283] | 293.20 ± 1.40 |

All four legacy intervals include 1.0; this fixed workload detects no clear
speed change, and does not prove equality. The six-thread final median is
34,106.1 files/s; historical 34,296.4 files/s is a separate contextual measurement.
The 56-conformer final rates at 1/2/4/6 threads are 5,633.9/9,095.9/13,361.7/13,066.2
files/s. Startup and small-workload variability limit scaling, and the six-thread
56-conformer ratio interval is wide, [0.9104,1.2914].

Final native workloads, one thread, inner timing per request:

| Workload | Free requests/s | Metal requests/s | Free latency, µs | Metal latency, µs |
|---|---:|---:|---:|---:|
| XYZ parsing | 173,100.5 | 51,591.8 | 5.78 | 19.38 |
| Electronic parsing/validation | 62,196.7 | 19,175.3 | 16.08 | 52.15 |
| Geometry features | 8,618.6 | 5,041.5 | 116.03 | 198.35 |
| Combined features | 6,548.8 | 3,045.7 | 152.70 | 328.33 |
| Features with budget-limited certificates | 117.8 | 117.4 | 8490.08 | 8517.82 |
| Two-row ensemble aggregation | 25,005.2 | 7,979.7 | 39.99 | 125.32 |

Request decoding, process startup and final JSON serialization are outside these
inner timers. Geometry includes XYZ parsing and validation. The certificate mode
adds total/regional certificates at a fixed 12,000-cell budget; not every target
is met at that budget, and radius certification is not timed here. This differs
from the 200,000-cell scientific refinement that met all 44 geometry targets.

Electronic old/new time ratios are 0.9985 [0.9942,1.0012] for free and 1.0035
[0.9966,1.0082] for metal: **no clear isolated parser latency gain**. Combined
ratios also include 1.0. Unchanged XYZ modes shift favorably by about 5.5–5.7%,
while unchanged aggregation shifts unfavorably by about 1.6–1.8%; all are retained.
Such shifts can reflect code layout/compiler/host effects and are not evidence
that removing WBO token allocations speeds those untouched operations. Several
batch intervals narrowly favor the candidate; they do not establish a general
pipeline speedup. The accepted benefit remains 30/110 fewer allocations and
exactly preserved scientific values.

Batch size 32, final molecular rows per second and median process peak RSS:

| Threads | Free rows/s | Metal rows/s | Free RSS, MiB | Metal RSS, MiB |
|---:|---:|---:|---:|---:|
| 1 | 6,672.2 | 3,101.0 | 12.01 | 15.62 |
| 2 | 12,510.3 | 5,799.2 | 14.74 | 18.40 |
| 4 | 22,802.6 | 10,525.7 | 20.42 | 23.98 |
| 6 | 28,174.8 | 13,054.5 | 26.18 | 30.11 |

The combined single-request process peaks are 10.69/12.38 MiB for free/metal.
CPU time, peak RSS, median/MAD/range and all eight paired observations appear in
[controlled native analysis](results/benchmark_controlled_20261207.json).
Process resource measurements include startup/transport even when inner timers
exclude them; RSS is not the allocation volume inside the descriptor loop.

The external comparison uses the same pinned packages and admitted common-point
radius workflow defined above, with eight alternating trials and one warmup:

| Scope | Workers/threads | Rust median ± MAD, ms | Morfeus median ± MAD, ms | DBSTEP-kernel workflow median ± MAD, ms | Morfeus/Rust | DBSTEP-kernel/Rust |
|---|---:|---:|---:|---:|---:|---:|
| fresh_process | 1 | 6.886 ± 0.057 | 753.890 ± 4.955 | 722.735 ± 4.696 | 109.48× | 104.95× |
| warm_workflow | 1 | 4.695 ± 0.006 | 477.801 ± 5.644 | 447.425 ± 1.523 | 101.77× | 95.30× |
| fresh_process | 6 | 3.501 ± 0.086 | 767.750 ± 5.984 | 763.243 ± 4.752 | 219.28× | 217.99× |
| warm_workflow | 6 | 0.956 ± 0.015 | 105.762 ± 3.231 | 95.552 ± 1.005 | 110.67× | 99.99× |

Each warmed observation is a median of three twelve-profile loops after an
untimed pass. Python multiprocessing and Rust thread pools have different startup
costs; fresh-process ratios include that cost. Warm timings exclude imports and
pool startup, but CPU/RSS records cover the entire process. No aggregate Python
pool memory ratio is inferred from wait4 peak RSS. DBSTEP's occupancy kernel uses
the shared points, not its default grid/public workflow. The historical
1,664,064-point admission is not relabeled a fresh validation count. New outputs
match the admitted tool-specific references; f32/f64 reduction differences remain.

The [controlled external journal](results/external_radius_controlled_20261207.json)
contains all timings, MADs, CPU/RSS, commands, environment, source hashes, outputs
and host gates. These results establish speed for this specified workload on this
host, not general chemical accuracy or universal performance. They remain separate
from the historical 107.49×/117.47× workflows. Hardware cycles, IPC and memory
bandwidth remain unmeasured; quantum chemistry and Python-interface stage costs
retain their earlier ordinary-load scope. No new production change followed timing.

# Computational cost and profiling

These are ordinary-load stage measurements on the shared workstation, not a
controlled competitive benchmark. No new speedup against another engine is
claimed. Process startup, input parsing and JSON serialization are included
unless a retained inner timing explicitly says otherwise.

| Stage and actual scope | Wall seconds | Child CPU seconds |
|---|---:|---:|
| Re-ingest normalized tables, assert all 325 rows identical | 0.87 | 0.83 |
| Re-audit all 79 identities / 1,465 original conformers | 3.72 | 3.71 |
| Six-ligand ETKDG/MMFF replay, 89 candidates / 44 retained states | 5.27 | 5.19 |
| 26 new gas GFN2-xTB optimizations, summed processes | 61.63 | 56.05 |
| 21 historical diagnostic xTB jobs, summed processes | 86.15 | 83.12 |
| Four ALPB(THF) xTB jobs, summed processes | 1.66 | 1.44 |
| Four PBE/def2-SVP single-point processes | 122.84 | 237.49 |
| Native 1,432-conformer panel, three frames, certified regions, first-state radius profiles | 718.65 | 2,006.88 |
| Native 44-conformer generated panel | 21.45 | 38.79 |
| Native quantum panel, 40 paired ensemble requests | 123.20 | 228.19 |
| Three first-state profiles, higher-budget retry | 18.29 | 51.96 |
| Three first states, tenfold tighter target | 19.54 | 30.84 |
| Reduce complete native outputs to 78 feature panels | 1.22 | 1.18 |
| Four endpoints, 92 model specifications | 32.07 | 32.02 |

Preparation replay asserts identical input-derived rows and audit records, all
178 saved embedded/optimized geometries, and every MMFF energy. Conformer count
is 89 embedded plus 89 optimized files, not 178 independent conformers. The
native quantum requests pair two energy models on common geometries; they are
not 40 independent experiments.

The complete original certified pass achieved about **1.99 conformers/s** for
this deliberately demanding multi-frame, multi-descriptor workload. That is not
comparable to a single finite-grid volume kernel. Its cumulative child high-water
RSS was 279,472 KiB. New xTB, DFT, feature reduction and modeling controllers
reported high-water values up to 87,776, 715,564, 194,180 and 175,752 KiB,
respectively. `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss` is cumulative over
the controller's completed children: it must not be subtracted or mistaken for
precise stage-local memory. The preparation summary's initial prose described
this too narrowly as per-process RSS; the keys and values are preserved and
this report gives the correct interpretation.

## Allocation and thread diagnostics

Identical request lists were measured with the plain adapter and an optional
Rust tracking allocator, using one or three Rayon threads. Every scientific
output matched after excluding timings. Atomic instrumentation can alter
scheduling and cost, and only one sample per condition was taken.

| Workload | Plain 1 thread wall | Instrumented 1 thread wall | Instrumented 3 threads wall |
|---|---:|---:|---:|
| 120 repeated finite-grid conformer requests | 3.670 s | 10.782 s | 4.226 s |
| Six certified conformers | 4.571 s | 4.421 s | 2.619 s |

The grid workload used only about 0.267 s CPU in the plain process; its long
wall time therefore cannot be interpreted as kernel throughput. Allocation
tracking records 1,601,335 calls / 180.6 MB cumulatively requested / 2.70 MB
peak requested live bytes for the one-thread grid workload. The one-thread
certified workload records 4,666,776 calls / 839.7 MB requested / 17.99 MB peak
live bytes. Three-thread certified peak live requested bytes rise to 36.94 MB.
These are allocator-requested bytes, not OS RSS or measured memory bandwidth.

The diagnostics identify certified integration and serialization/allocation as
material costs for this research panel. They do not isolate a reliable parallel
scaling factor or justify production optimization during the chemistry campaign.
No quiet window was required because no controlled superiority claim is made.

## End-to-end interpretation

The historical 107.49× and 117.47× matched Morfeus speed ratios and 34,296.4
files/s six-thread result remain workload-specific historical evidence. They
cannot be extrapolated to the present certified/quantum workflow. The timed
stages above differ in ligand and conformer coverage, so summing them does not
produce a matched per-ligand benchmark. Source retrieval, failed HTTP attempts,
manual structural review, builds and repeated validation also consume campaign
time. Start/end receipts permit reconstructing computational execution, while
human/source-review time was not independently instrumented.

StericX can make repeated descriptor calculations inexpensive in historical
finite-grid workloads. This campaign does not quantify its fraction of total
quantum-workflow speedup against a controlled alternative. Higher-level searches,
geometry optimization and data curation remain separate bottlenecks.

Evidence: `preparation_profile_v1/summary.json`, `profiling_v1/summary.json`,
native and model process `receipt.json` files, and quantum per-state logs in the
private evidence bundle. None of these measurements removes an earlier failed
or slower run.

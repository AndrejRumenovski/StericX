# Bounded reliability results

[Raw compact observations](results/stress.json) and [generator](stress.py) cover one long-lived CPython 3.11 process, ordinary host activity, initial production wheel before build-path remapping. Each of four successive 37.5 s intervals compared every returned dictionary with a one-worker result. A call submitted 56 rows, eight cycles of 4, 16, 64, 128 and 512 atoms, an explicit metal fixture and an intentionally invalid XYZ. Each concurrent round waited for all clients. Latency is per round, including queueing. Throughput includes rejected records and the equality checks. These diagnostics cannot support speed rankings.

| Clients × workers each | Rows / known errors | Rows/s | Round p50 / p95 / p99 ms | CPU seconds per elapsed second | End minus start RSS MiB |
|---|---:|---:|---|---:|---:|
| 1 × 1 | 151,928 / 21,704 | 4,051 | 13.39 / 14.31 / 15.80 | 1.00 | 5.17 |
| 1 × 2 | 227,864 / 32,552 | 6,075 | 8.79 / 9.62 / 11.57 | 1.53 | 1.27 |
| 1 × 4 | 303,576 / 43,368 | 8,094 | 6.49 / 7.28 / 9.34 | 2.12 | 1.94 |
| 4 × 1 | 364,448 / 52,064 | 9,719 | 21.35 / 24.00 / 24.92 | 2.58 | 15.32 |

1,047,816 calculations, 149,688 expected failures (one seventh), zero unexpected outcomes, order differences, timeouts, crashes or deadlocks observed. Peak parent RSS 74,735,616 bytes. Resident allocations grew at configuration changes. The four-client segment moved from 40,587,264 bytes to 56,512,512 after about two seconds and ended at 56,651,776. A short plateau cannot rule out slower leakage. [Memcheck](results/checks.json) measured 506 allocations, 480 frees and 675,129 requested bytes for one CLI computation. This is allocation traffic for one process, separate from Python peak RSS.

## Failure and recovery controls

- Two generated 4,196,496-byte PH3 export requests with a truncated line between them stress transport using a padded provenance string. No claim about millions of orbitals. With a 64 KiB file limit the child failed and marked the report incomplete. A fresh destination without that limit produced success/error/success, exact valid-row agreement, exit 3 and peak RSS 83,836,928 bytes. Parent virtual address limit 2 GiB. No deliberate system-wide exhaustion.
- [Advanced tests](results/checks.json) exercise 1,000 distinct synthetic conformations, verify the arithmetic mean and compare 100 six-radius requests including reuse. A SIGINT to the test's own streaming child left 256 valid records in this run. A valid prefix or final report is not guaranteed after an arbitrary signal. Never resume by identity alone. Quarantine incomplete output, validate input and positional hashes and restart to a fresh private directory.
- [Reader failure](results/json_recovery.json) reproduced a Python 3.11 RecursionError before a valid row. The adapter now isolates decoding and reserialization recursion errors, and rejects duplicate JSON keys instead of silently accepting the last setting. Python 3.12's decoder accepted deeper nesting. [Ordered recovery](results/workflow.json) includes numerical budget rejection, explicit unmet status, a deliberately changed feature and a corrupt comparison file. No original reference was edited.
- [Final wheel](results/native.json) handled 10,000 synthetic lines at [1 thread](results/mixed1.json) and [4 threads](results/mixed4.json), no failures or comparison differences. Five distinct geometries. The latter run includes reading and comparing a reference and a different batch size. Do not infer scaling from that pair.

Initial workspace reserve and estimates are in [baseline](BASELINE.md). New local campaign directory measured 2.9 GiB before final archive checks. The clean temporary build used 247,789,773 logical bytes and was removed automatically. Workspace free after builds was about 267 GiB. No additional corpus download or migration. This exercise does not cover a day-long run, arbitrary client data, hostile resource contention or a million unique structures. Repeat to agreed duration and memory limits on the pilot host.

## Performance decision

[Existing profiles](../commercial_readiness/INDUSTRIAL_BENCHMARKS.md) identify occupancy, certified refinement, aggregation and transport. Keep the measured bounded buffering improvement. No customer workload locates the next economically significant bottleneck. Do not infer a kernel regression from end-to-end JSON timings or optimize away output validation. No further optimization accepted.

## Final artifact confirmation

A [second 90-second run](results/final_stress.json) on the exact packaged wheel in the CPython 3.12 environment covered 628,936 rows, including 89,848 expected errors and zero unexpected outcomes. Peak parent RSS was 72,548,352 bytes. The packaged CLI repeated Memcheck with 506 allocations, 480 frees, 675,095 requested bytes, zero errors and 706 bytes still reachable. [Both allocation receipts](results/checks.json) retain the byte-count difference. The final free-space check showed about 265 GiB on the workspace volume, above the 252 GiB reserve. Volume-wide changes include shared target caches and any unrelated host writes.

# Frozen commercial-readiness baseline

Frozen on 7 December 2026 before production edits. Incoming commit:
`bcc9ab6c0908e803d294f50d790f099ff23e31d1` (main). The only incoming untracked
content was `docs/media/`; it is outside this campaign and separately hashed.

The [machine-readable manifest](results/baseline_manifest.json) records SHA-256
and byte counts for **22,517 tracked files (2,344,918,098 bytes)**, the incoming
Git commit/index, thirteen historical output lanes, every scientific source
file and constant table, both Cargo dependency graphs including exact resolved
versions/licenses, hardware, toolchains and the post-benchmark source diff.
[API declarations](results/baseline_api.json) freeze 480 public declarations
and methods with source locations; complete signatures are preserved by the
source hashes and local source archive. This is an inventory, not an assertion
that every declaration is a production-supported scientific feature.

Local recovery material: `.stericx/commercial_readiness/baseline/source.tar`,
`tracked_index.z`; their hashes are in the manifest. Recreate the incoming
source with `git archive bcc9ab6c src tests python examples Cargo.toml Cargo.lock
LICENSE-MIT LICENSE-APACHE`. Do not overwrite a working checkout or old receipts.
The freezer refuses an existing destination.

## Recovery of the December 7 state

The controlled campaign closed at `2b568c63`. Its exact source/evidence seal is
`docs/coordination_electronics/results/source_manifest_final_20261207.json`.
Four sealed paths differ in the incoming checkout: `src/coordination.rs`,
`src/electronic/descriptors.rs`, `python/stericx/__init__.py` and
`python/tests/test_coordination_electronics.py`. The complete diff is preserved
in the baseline manifest. Commits `e3a43de6` and `bcc9ab6c` format existing code
and replace tensor index loops with ordered iteration for Rust 1.100 Clippy;
they retain the same row-major accumulation order. The benchmark source is
recoverable from Git; we preserve the later maintenance fixes and verify their
scientific behavior instead of resetting the repository.

## Protected historical evidence

| Historical result | Scope / authoritative evidence |
|---|---|
| 128,021 exact scientific outputs | Thirteen lanes, including errors and ordering; `coordination_electronics/results/historical_exact.json` |
| 34,106.1 files/s | Controlled six-thread, 10,000-calculation legacy workload; not 10,000 independently sampled molecules |
| 110.67× Morfeus workflow ratio | Matched warmed six-worker workflow, frozen coordinates/radii/definitions |
| 99.99× DBSTEP workflow ratio | Matched occupancy-kernel workflow on common points; not default DBSTEP API |
| 62,196.7 free / 19,175.3 metal requests/s | Warmed native electronic extraction; excludes external quantum calculations |
| 403 Rust / 74 Python tests | Prior all-feature Rust and locally installed Python-wheel suites |
| 4,126 electronic comparisons | Sixty source-seeded GFN2 results; seven canonical exports, six accepted / one rejected |
| Certified continuous / regional / radius volume | Explicit bounded geometric algorithms; target status and failures retained |

Timing configurations, per-trial data, hardware and dispersion remain in
[the controlled performance report](../coordination_electronics/PROFILING_REPORT.md)
and its linked receipts. These values are historical and workload-specific.
They are neither new measurements nor universal performance/accuracy guarantees.

All previous campaigns remain authoritative historical evidence:
[coordination/electronics](../coordination_electronics/FINAL_REPORT.md),
[predictive chemistry](../predictive_chemistry/FINAL_REPORT.md),
[experimental validation](../experimental_validation/FINAL_REPORT.md),
[occupancy precision](../occupancy_precision/FINAL_REPORT.md), and
[ultimate engine](../ultimate_engine/FINAL_REPORT.md). This includes negative
prediction results, reference disagreements, rejected optimization candidates,
failed external calculations, missing sources, and unmet certified tolerances.
No fixture or historical report is relabeled to make the new campaign pass.

## Environment and comparison rules

Incoming native toolchain: rustc 1.97.0 / LLVM 22.1.6; declared MSRV 1.85.
Rust package 0.3.0; Python package 0.4.0rc1; PyO3 0.28.2 with abi3-py311.
The dependency manifests include 43 external packages for the root graph and
51 for the Python graph (including target-specific dependencies). Production
Python has no mandatory Python runtime dependencies beyond the extension.
Root `pyproject.toml` describes research tooling, not the Python wheel.

Source/specification constants are frozen by their full source bytes, including
Bondi/covalent tables, legacy grid predicates, center distances, energy conversions,
and thermodynamic constants. No constant will be tuned to match a competitor.

Run receipts go to `docs/commercial_readiness/results/`; full stdout/stderr and
GNU time resources go to `.stericx/commercial_readiness/checks/`. Checks record
commands, source commit and selected numerical environment variables. Subsequent
source changes must additionally be bound by the final source manifest. Ordinary
host activity is diagnostic timing; a controlled claim requires unchanged
historical stability gates. No unrelated process may be paused.

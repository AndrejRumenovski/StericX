# Reproduction and evidence inventory

The repository contains the scientific implementation, tests, preparation and
calculation controllers, frozen protocols, compact result tables, source
structures, figures and a compressed scientific evidence bundle. Raw outputs
are never replaced by a successful retry. The compact bundle also retains the original retrieved source files, baseline
source snapshot and every benchmark trial/resource record. A local diagnostic
archive additionally retains large profiles, benchmark stdout tables and
reference-comparison logs.
`results/archive_manifest.json` identifies both archives by SHA-256 and describes
their exclusions. Each archive contains a per-file `CONTENTS_SHA256.json` and
is fully re-read and hash-verified after creation.

The compact archive contains actual new quantum inputs/outputs, geometries,
admission audits, accepted/rejected feature requests, all raw predictions,
fold membership, tuning choices, training transformations, model configurations,
domain thresholds, uncertainty resamples/summaries and failed experiments.
Paths in historical receipts retain the original workspace for provenance.
Controllers derive the working root from their own location; a new run should
use a fresh checkout/output directory. Existing evidence directories deliberately
raise `FileExistsError` instead of silently replacing records.

## Source history

| Commit | Accepted work |
|---|---|
| `16066f69` | Frozen original production engine and previous campaign |
| `1482aeb3` | Source/input/environment baseline and historical evidence inventory |
| `2be7e390` | Experimental protocol and prospective hypotheses |
| `e1edf351` | Explicit metal-centered API and atom policies |
| `d780bf2d` | Validated electronic extraction and units/spin handling |
| `9df4d1af` | Integrated features, ensembles, domains and Python bindings |
| `7c03a392` | Reproducible quantum and grouped-model controllers |
| `49dedd72` | Isolated WBO allocation reduction |
| `9a0c325f` | Ensembles, experimental-source audit and independent geometry controls |
| `f03a0e6b` | Source-isolated performance controls and tensor reference checks |
| `5dee47de` | Explicit nine-scaffold holdout and unchanged inner tuning |
| `b40d5b7a` | Bounded DFT failures, rescheduling receipts and final electronic integration |
| `bb4de44c` | Complete scientific reports, regression receipts and immutable evidence archives |
| `fe831955` | Pinned external performance comparison and requirement audit |
| `58aac1e1` | Bounded process-restoration guard for the explicitly authorized quiet window |

The final documentation/evidence commits are discoverable with
`git log --oneline -- docs/coordination_electronics`. Their own IDs are not
embedded recursively into files they hash. `results/source_manifest.json`
seals the original report/evidence commit. `results/source_manifest_addendum_v1.json`
seals the November completion audit and external-comparison additions.
`results/source_manifest_final_20261207.json` seals the final controlled-timing
controllers and reports. Commit labels alone are not treated as input validation.

## Environment

`results/environment.json` records Python, installed distribution versions,
rustc/Cargo, operating system, CPU and thread topology. The recovered QC
environment uses Python 3.12, PySCF 2.15.1, geomeTRIC 1.1.1, dftd3 1.7.0,
RDKit 2026.9.3, NumPy 2.5.5, SciPy 1.18.1 and scikit-learn 1.9.1. The full
version list is retained rather than relying on these highlighted packages.
Local xTB is version 6.4.0. External reference comparisons deliberately use
the pre-existing pinned environments, with Morfeus 0.8.0 and DBSTEP 2.2.0;
their receipts record the executable and exact packages. Those environments
must not be silently substituted with the recovered QC environment.

The scripts use `/tmp/stericx-coordination-qc/bin/python` for external jobs.
Create that environment in an isolated reproduction session or explicitly
adapt the executable paths and record the change. Do not delete an existing
environment or evidence directory to rerun a command. Cargo dependencies are
fixed by `Cargo.lock`; the Rust minimum supported version is 1.85.0.

## Fast replay without quantum recomputation

From the repository root:

```bash
cargo build --locked --release --example coordination_features
python3 docs/coordination_electronics/replay_portable.py \
  --bundle docs/coordination_electronics/results/scientific_evidence.tar.gz \
  --output .stericx/coordination_electronics/portable_replay_new
cargo test --locked --all-targets
cargo +1.85.0 test --locked --all-targets
```

The replay verifies every compressed evidence member, reads the archived inline
quantum/geometry requests without extracting or rewriting source files, and
recalculates 85 requests through the current Rust executable: 80 integrated
GFN2 rows and five representative DFT requests, including the rejected original
response. It compares
all descriptors, errors, raw electronics, provenance and bounds exactly, excluding
only keys explicitly ending `_seconds`. The completed archive replay reproduces
all **85 requests exactly**, including the rejected tensor; its receipt is
[portable_replay.json](results/portable_replay.json). The portable bundle contains
3,153 hash-verified files (63,093,775 compressed bytes); the local diagnostic
archive contains 5,517 files (305,094,570 compressed bytes).

A separate fresh statistical rerun reproduces all **46,800 raw predictions in
eleven evaluation files exactly**, including domain assessments, leverage,
similarity, observed values and fold identities. It refits models and does not
reuse fitted objects. The process takes 27.51 s under ordinary activity;
`results/model_reproduction.json` records the complete comparison.

For Python tests, build the extension from the **python** subdirectory with
`maturin develop --release --locked`, then run the repository's Python pytest
suite. The first attempt from the repository root failed because that pyproject
does not declare the binding build system; the corrected command and both
receipts are preserved. No package was published.

## Regenerate the chemistry and models

In a fresh checkout, restore the compact archive's files under their archived
relative paths or reacquire original files using `acquire_sources.py`. Every
source must match its saved SHA-256 before being reused. Original server
availability is not guaranteed; 403/404 responses are retained as failed
retrievals, not parsed as scientific files.

The controllers document their exact arguments and output directories. The
executed sequence is:

1. `ingest_lu.py`: workbook and independently graph-mapped published XYZ files;
   `prepare_crystals.py`: symmetry-expanded CIF structures and bond-table checks.
2. `run_xtb_campaign.py`: source single points and prospective optimization
   subset; `extract_features.py`: structure checks and Rust feature extraction.
3. `modeling.py`: frozen matched observations/panels, nested training-only fits
   and raw domain/prediction records; `summarize_models.py`: fixed-result metrics
   and paired bootstrap without selecting new parameters.
   `scaffold_sensitivity.py` adds the separately locked nine-Murcko-scaffold
   holdout with unchanged panels and inner tuning.
4. `coordinated_ensembles.py`, `evaluate_ensembles.py`: fixed-seed generation,
   outcome-independent structural admission and matched 370-row comparison.
5. `nickel_comparison.py`, `solvent_sensitivity.py`, `run_dft_campaign.py` and
   `refine_response.py`: independent structural/method/response sensitivities.
   `preserve_failed_pd.py` retains the timed-out trajectory and runs a distinct
   source-geometry single point; it does not admit the failed geometry.
   `robust_ni.py` tests a bounded second-order SCF pilot. `parallel_ni.py`
   reschedules the three remaining independent Ni jobs at unchanged settings;
   its administrative interruptions are distinct from SCF failures. To reproduce
   the calculations alone, use the saved per-job commands without repeating the
   queue-management signals.
6. `audit_evidence.py`, `source_sensitivity.py`, `axis_controls.py`,
   `analyze_geometries.py`, `refine_certificates.py`, `validate_exports.py` and
   `summarize_quantum.py`: independent checks, declared secondary comparisons,
   numerical bounds and final integration.
7. `historical_reliability.py`: preserve old predictions, test new domain warnings
   and separately fit bounded fractional means.

Saved prospective locks precede each corresponding fit or generated-state
selection. The generated ensemble extension and source-conflict sensitivity
are labeled secondary; they are not retroactively called the primary protocol.
Full command arrays, environment overrides, stdout/stderr, timeout and process
return status live beside each external calculation. Relative source structures
and quantum coordinate hashes make all atom joins inspectable.

Historical engine replay uses `scripts/replay_scientific_remediation.py` with the
validated observer adapter and original oracle identified in the saved build
receipt; `docs/ultimate_engine/compare_replay.py` compares against the unchanged
128,021-record baseline. Large historical output JSONLs remain in their original
protected local lanes and are not redundantly packed into the compact archive.
Their exact manifests, lane hashes and final comparison are committed in
`results/historical_exact.json`. All 7,464 original molecular files and thirteen
historical lane files remain unchanged according to `results/preservation.json`.

## Profiling and controlled timing

`prepare_performance.py` builds original/final engines; `prepare_parser_control.py`
builds an identical harness with only the pre-optimization parser. `profile_new.py`
collects ordinary-load timings, allocation counts, Callgrind and Memcheck;
`profile_preparation.py` separates conformer generation from metal placement;
`python_overhead.py` measures public interface costs.

After all other jobs finish and the user confirms a quiet window:

```bash
python3 docs/coordination_electronics/controlled_benchmarks.py \
  --output .stericx/coordination_electronics/benchmark_new \
  --quiet-window-confirmed
```

The host gate can refuse a busy computer. Use `--diagnostic` only when explicitly
reporting ordinary-load measurements. Never relabel diagnostic results as quiet
benchmarks. The completed `benchmark_diagnostic_v1` contains 504 executions and
fails both quiet endpoints; its complete records are preserved. The separately
authorized controlled runs completed on 7 December, as recorded below. `summarize_performance.py`
produces the fixed paired descriptive intervals and process-resource tables. Raw trials and failed gates are retained, with no outlier deletion.

Hash reproduction is stricter than numerical portability. Different BLAS,
compiler, platform or quantum-program versions may produce small floating-point
differences or different optimizer trajectories. Such a run needs independent
tolerance/chemical validation and cannot be described as a bit-exact restoration.

## Completion-audit performance supplement

The original archives and source manifest remain unchanged. The separate
`results/performance_supplement_manifest.json` identifies an additional verified
bundle containing the newly built external control, exact prior admission
witnesses, twelve preflight and 108 ordinary-load executions, dependency-drift
rejection, controller-hash refusal and corrected pinned build. Restore it beside
the original bundle; do not overwrite a nonidentical existing historical file.
`prepare_external_control.py` and `external_radius_benchmark.py` reproduce this
comparison. The latter requires the historical Git controller at `69faf820`;
its recovered exact source is also preserved beside each new run.

This addendum does not alter production descriptors, predictions, original
molecular files or earlier raw evidence. The new source manifest documents the
additional controllers and November reports. The subsequent controlled run uses
explicit user confirmation and the unchanged host gate.

## Final controlled evidence and restoration

On 7 December the user explicitly authorized proceeding and pausing Warp and
unnecessary processes. `quiet_window_guard.py` uses exact PID, executable, owner
and process start-time identities, individually signals only the authorized GUI
targets, and restores them on release, handled interruption or a bounded deadline.
The saved plan, source snapshot, events, environment and independent restoration
receipt are archived. All three paused identities resumed at 19:54:31 UTC and
were checked at 19:54:36 UTC. No process was killed. Do not replay stale process
IDs from this campaign on another session; create and inspect a new identity plan.

The exact completed benchmark commands were:

```bash
python3 docs/coordination_electronics/controlled_benchmarks.py \
  --output .stericx/coordination_electronics/benchmark_controlled_20261207_v1 \
  --quiet-window-confirmed
python3 docs/coordination_electronics/external_radius_benchmark.py \
  --phase timing --quiet-window-confirmed \
  --output .stericx/coordination_electronics/external_radius_controlled_20261207_v1
python3 docs/coordination_electronics/summarize_performance.py \
  --benchmark .stericx/coordination_electronics/benchmark_controlled_20261207_v1
python3 docs/coordination_electronics/archive_controlled_evidence.py
```

Use fresh output names for a new experiment; the archived controllers reject
overwriting evidence. The archive script is intentionally tied to the completed
run names and verifies rather than regenerates the scientific calculations.
It checks 612 successful executions, unchanged input/binary/source bindings,
raw stream/resource hashes, all four host endpoints and process restoration.
Its first audit rejected an incorrect count of protected files: 168 source/test/
example files plus two root Cargo files are 170, not 168. The rejected controller
and error are preserved; the correction changes neither data nor acceptance gates.

`results/controlled_archive_manifest_20261207.json` identifies a compact bundle
of **1,469 verified files** (2,754,214 compressed bytes) and a local complete
timing bundle of **2,473 files** (38,021,617 compressed bytes). Both contain
per-file SHA-256 inventories and were fully re-read after creation. The compact
bundle retains every journal, timing/resource/host record, fingerprints and
external raw output; repeated native non-JSON streams are in the local bundle.
All three earlier archives were separately hash-verified unchanged. The initial
failed I/O-readiness sample is included. All 612 ordinary-load executions remain
distinct from the 612 new controlled executions.

[The final audit](results/completion_audit_final_20261207.json) extends the prior
audit without overwriting it. The final source seal is generated after report
edits; its pre-evidence-commit HEAD avoids recursive commit/hash claims. Production
code has not changed since its full Rust/MSRV/Python/scientific replay, so those
receipts remain applicable; benchmark and archival checks add new evidence rather
than pretending to rerun unrelated unavailable platform or quantum-method tests.
The fresh `results/preservation_final_20261207.json` re-hashes all original
protected files, 7,464 molecular inputs and thirteen historical lanes and matches
the earlier preservation receipt exactly. It is a new hash check, not a claim
that all 128,021 descriptor calculations were redundantly rerun during timing.

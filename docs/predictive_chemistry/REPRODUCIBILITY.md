# Reproducibility and evidence inventory

The authoritative engine remains the production Rust source at the frozen
baseline. The independent research adapter depends on that crate by path.
Frozen outputs include failures and negative models. Scientific fields reproduce
exactly in the local fresh replay; runtime fields are intentionally excluded from
scientific equality. Exact local replay is not a promise of bitwise equality
across different CPU architectures, BLAS implementations or dependency versions.

A separate committed-source checkout restored all 7,408 private-bundle files
and recalculated the final feature tables and every model/fold/prediction exactly.
This second check uses the frozen native calculations; the full native replay
was completed independently in the original workspace. Its receipt and retained
output hashes are in `restore_verification.json`. The duplicate temporary tree
was removed after retaining its replay outputs beside the private bundle.

## Source versions

| Commit | Accepted work |
|---|---|
| `828b03d2dd6b4ec538bbe2e9a6755b362642ff0a` | Original production/scientific baseline |
| `6eed72d0` | Freeze external protocol and scientific scope before new numerical curation |
| `e343d85f` | Immutable production/source and 128,021-row baseline inventory |
| `5f2394af` | Source-audited ingestion, structure and native research adapters |
| `34c05ee2` | Structural conflicts and completed quantum diagnostics |
| `a3b955fa` | Grouped predictive results, numerical sensitivity, coverage retry and unfavorable extrapolations |
| `3c8bc923` | Full native/model replay, final reports, environment and regression audit |

Subsequent commits add the reproducibility controllers, final reports and evidence
seal; obtain their exact IDs with `git log -- docs/predictive_chemistry`.
`reproduction_v1/summary.json` pins every production source, Rust lockfile, adapter
and analysis file used in the fresh replay. `protocol_lock.json` preserves the
original SHA-256 `0159d5e3f1403689f2f568d9b57122b1a8cd2130f4c701e6e181b5d7a7f6d735`.
The amendment ledger records changes and prior outcome exposure without rewriting
the original protocol.

## Inputs, archive and restrictions

`evidence_manifest.json` inventories the complete private research bundle by
relative path, byte count and SHA-256. The bundle is retained locally at
`.stericx/predictive_chemistry_bundle_v1/evidence.tar.gz`. It includes original
source responses and geometries, actual energies, failed HTTP bodies and
receipts, all native/model versions, fresh historical output rows, reference
residuals and validation logs. Regenerable compiler targets, installed binaries
and the duplicate unchanged engineering source tree are omitted explicitly.

The frozen bundle contains **7,408 files**, 3,508,714,211 uncompressed bytes and
751,489,509 compressed bytes. Its SHA-256 is
`16f91ce373802f4c70449ca1b10178f08fe4c7be02700ee3951de52abc6ede6a`.

The repository's `.gitignore` says third-party copyrighted source data are used
locally and not redistributed. Accordingly, the private bundle containing
publisher PDFs/archives is **not committed**. Its hash manifest, controllers,
derived scientific results and reports are committed. Original license notices
remain applicable; availability does not grant unrestricted redistribution.
For a separate machine, transfer the private bundle only where permitted or
reacquire the cited inputs and require the same hashes. A changed live source
must become a new lane, not silently replace a frozen input.

```bash
# Verify every archived payload and its existing local counterpart.
.venv/bin/python docs/predictive_chemistry/archive_evidence.py verify

# Restore missing files; changed existing files cause a hard failure.
python3 docs/predictive_chemistry/archive_evidence.py restore \
  --archive /path/to/private/evidence.tar.gz
```

An alternative `--destination /path/to/checkout` restores only beneath that
directory. Archive traversal, symlink members and duplicate names are rejected.
Every file is hash-checked; restoration refuses overwrites. The fresh new-native
reproduction does not require network retrieval. Full historical reference reruns
also use the existing earlier campaign's independently pinned inputs/tools; their
fresh outputs and logs are already included in this bundle.

## Environment

`environment.json` records Python/platform, CPU details, Rust/Cargo versions,
installed analysis and QC packages, executable hashes and the source commit.
Exact installed versions are in `requirements-analysis.txt` and
`requirements-qc.txt`. The analysis uses Python 3.12, RDKit 2026.3.4, NumPy 2.5.1,
SciPy 1.18.0 and scikit-learn 1.9.0; the separate QC environment uses PySCF 2.15.1.
Cargo.lock files pin Rust dependencies. The native replay uses three Rayon
threads and one BLAS/OpenMP thread. xTB 6.4.0 uses one thread; DFT uses two.
No paid computational resource was used.

New random seeds are **20261129** for embedding, bootstrap, perturbations and
stochastic estimators. Historical generated diagnostic geometries retain seed
**20261124**. State membership, selection order and duplicate criteria are
explicit in the request/selection JSON files. Saved SCF/xTB logs report actual
convergence, rather than inferred success from file existence.

## Recalculate native descriptors and models

Run from the repository root after restoring the private inputs. Always choose
a new output directory; the controllers refuse to reuse frozen output folders.
The `--offline` native build assumes the locked Cargo dependencies are available
in the local cache. On a new machine, retrieve them once using `cargo fetch
--locked --manifest-path docs/predictive_chemistry/observer/Cargo.toml`.

```bash
.venv/bin/python docs/predictive_chemistry/reproduce.py \
  --output .stericx/predictive_chemistry/reproduction_NEW

# Statistical replay using already frozen native calculations.
.venv/bin/python docs/predictive_chemistry/reproduce.py --fast \
  --output .stericx/predictive_chemistry/reproduction_FAST_NEW

.venv/bin/python -m unittest discover \
  -s docs/predictive_chemistry -p test_pipeline.py -v
```

The completed `reproduction_v1` rebuilt the current adapter, reran all original
mapped requests, radius retries, generated-state descriptors, paired quantum
requests and the tighter-precision subset. It then reconstructed all 78 feature
panels and every fold, tuning result, diagnostic and prediction for the 92 final
model specifications. All scientific fields matched exactly. The controller
checked its source hashes again after completion.

`profile_preparation.py` separately replayed ingestion and all identity audits,
and reproduced 178 embedded/optimized files and their MMFF energies exactly.
Its named output is also immutable; for another run choose a new workspace in
a copied controller and retain the change. This replay measures preparation
cost and does not introduce a new conformer-selection rule.

Individual entry points are `ingest.py`, `prepare_structures.py`,
`map_atom_order.py`, `generate_conformers.py`, `features.py`, `modeling.py`,
`sensitivity_models.py`, `analyze_quantum.py`, and `analyze_precision.py`.
Most preparation controllers deliberately name immutable versioned directories;
they are not overwrite-in-place commands. Frozen requests and the consolidated
replay are the default reproduction route.

## Recalculate quantum subsets

The saved optimized coordinates and energies are sufficient for native/model
replay without repeating electronic structure. To repeat the new gas calculations
with the locally installed, hashed xTB executable:

```bash
.venv/bin/python docs/predictive_chemistry/quantum.py \
  --requests .stericx/predictive_chemistry/generated_new_v2/xtb_requests.json \
  --output .stericx/predictive_chemistry/quantum_NEW

.venv/bin/python docs/predictive_chemistry/quantum.py \
  --requests .stericx/predictive_chemistry/solvent_requests.json \
  --solvent thf --output .stericx/predictive_chemistry/solvent_NEW
```

The controller records version/charge/spin/method, convergence, retained full
precision XYZ, four-decimal descriptor SDF, stereo/graph checks and CPU/wall
cost. A different installed xTB path requires an explicitly recorded controller
configuration change. Historical requests additionally refer to the preserved
earlier campaign inputs; all actual starting XYZ files remain in each job folder.

For DFT, `dft_new_v1/selection.json` fixes four geometry paths and IDs. Create
fresh per-state output folders and invoke `dft.py --worker ABSOLUTE_XYZ --out
NEW_FOLDER` using the pinned QC Python environment. The XYZ path must be within
this repository for provenance recording. Settings are hard-coded in the saved
controller and described in the quantum report; compare converged energies
within documented numerical tolerances, not process timing or HDF5 byte identity.

## Regression record

| Check | Actual result |
|---|---|
| Historical 13-lane exact-output comparison | 128,021 rows, zero differences, including errors and serialized floating-point outputs |
| Historical chemistry/certification replay | All checks pass, including 167 analytical, 96 regional and 24 radius-profile cases, published/generated descriptors and historical statistical results |
| Current and Rust 1.85 tests | 385 tests each, zero failures/ignored, after unchanged runtime fixtures were restored to isolated source copy |
| Format, clippy, rustdoc | Pass |
| Cross-target compilation | aarch64 Apple and x86-64 Windows MSVC checks pass; not physical execution |
| Fresh Python binding wheel/tests | 71 tests pass |
| Existing Python research tests | 156 pass |
| New chemistry/statistics tests | Five pass, including normalization, regional reductions, paired statistics, training-only scaling and held-out-label leakage witness |
| DBSTEP upstream | 413 pass, three skips for optional RDKit/PyMOL capabilities in its separate reference environment |
| Archived Morfeus artifact verification | Pass; this integrity check is distinct from fresh reference computation |
| Fresh geometry and Kraken reference reruns | Commands complete in inferred/topology lanes; actual residuals/errors retained and interpreted below |

Initial isolated Rust/MSRV tests failed because a source-only archive omitted
unchanged runtime fixtures. The failed logs remain, with a fixture amendment and
separate successful receipts. `engineering_v1/summary.json` therefore correctly
retains `all_commands_succeeded=false`; the corrected receipts are the final
test evidence. No test assertion or production result was weakened.

Independent-reference controllers intentionally retain `scientific_pass=false`
pending interpretation; command success is not a blanket equivalence certificate.
The geometry reference table retains 446 operation-error rows, including explicit
degenerate/planar frame rejections, rather than deleting inconvenient cases.
Kraken inferred topology retains eight connectivity disagreements and 16 operation
errors. Pyramidalization p agrees with the independent reference to RMSE about
2.27×10⁻⁸ across 31,721 conformers. Published Sterimol conventions have nonzero
residuals (L/B1/B5 RMSE about 0.135/0.113/0.114 Å); these already documented
differences are preserved. Fresh exact historical equality establishes no new
regression, not agreement between all descriptor conventions.

`validation_summary.json` binds these checks to actual receipts. The four older
stringent regional numerical-budget failures remain, as do unavailable original
Boltzmann energies and all structural/error exclusions. Scientific applicability
to chemistry is assessed separately in the final report.

The final `campaign_seal.json` binds reviewed reports, controllers, derived
results and manifests. Verify it with
`python3 docs/predictive_chemistry/seal_campaign.py --verify`.
[COMPLETION_AUDIT.md](COMPLETION_AUDIT.md) maps all requested phases to evidence
and the remaining scientific limits.

# Requirement-by-requirement completion audit

This audit concerns the complete requested campaign. “Complete within feasible
scope” means the requested investigation or implementation was performed and
its limits are recorded; it does not mean a hypothesis was supported or a
quantum method was proved accurate. **The goal is not complete while controlled
timing remains pending.** Automatic continuation supplies no quiet-window approval.

The audit starts from committed evidence at `bb4de44c`, the current production
source hashes and actual process/test receipts. The original production baseline
is `16066f69`. No release, publication, GUI or paid computation is part of this work.

| Phase | Disposition | Authoritative evidence and scope |
|---|---|---|
| 0 Inspect/freeze | Complete | [Baseline](BASELINE.md), baseline manifest, [preservation](results/preservation.json): 494 protected original files inspected, 7,464 molecular files and thirteen historical lanes unchanged; five additive source/binding edits enumerated |
| 1 Coordination research | Complete within feasible scope | [Chemistry](COORDINATION_CHEMISTRY.md): primary Pd ligation/mechanistic literature, experimental Ni chelate evidence, explicit oxidation/spin assumptions and no active-catalyst claim |
| 2 Verified structures | Complete within feasible scope | [Registry](results/structure_registry.json): 51 published computational structures and three experimental Ni structures; source hashes, atom maps, donor partitions and stereochemical conflicts retained |
| 3 Preparation | Implemented and exercised | [Explicit API](API_USAGE.md), `src/coordination.rs`, generated/source-seeded controllers and `tests/coordination.rs`: mandatory charge/multiplicity/mapping, complete partitions, explicit origins and rejection of invalid declarations |
| 4 Quantum optimization | Complete within feasible scope | [Quantum study](QUANTUM_GEOMETRY_STUDY.md), [receipts](results/quantum_receipt.json): 51 GFN2 single points, 62 converged GFN2 optimizations with separate admission, four admitted representative DFT exports; Pd optimization, Ni triplets and solver-pilot timeouts retained; no frequency/minimum or solution-free-energy claim |
| 5 Metal-centered sterics | Implemented and independently checked | `src/coordination.rs`, opt-in frame API, [geometry references](results/geometry_reference.json), [certificates](results/certificates.json), [Ni selections](results/nickel_features.json): metal exclusion, selected/all/ancillary occupancy, distances/angles/bite, regions/radii/accessibility and explicit axes |
| 6 Free/coordinated comparison | Complete within available matches | [Comparison](FREE_VS_COORDINATED.md), [changes](results/geometry_changes.json), [axis controls](results/axis_controls.json): published/relaxed matched Pd ligands, Ni crystals and extracted bound ligand; no invented experimental free Ni or coordinated Pd structures; preparation/frame effects are disclosed |
| 7 Electronic methodology | Complete | [Definitions](ELECTRONIC_METHODOLOGY.md): orbital/spin occupations, units, named charge/bond schemes, dipole, tensor/ESP sampling and method dependence; unavailable ionization/attachment calculations are not fabricated |
| 8 Rust extraction | Implemented | `src/electronic/`, `src/featurization.rs`, bindings and actual xTB/PySCF fixtures: strict versioned/native contracts, convergence, structured errors, missing values, atomic correspondence and deterministic feature order |
| 9 Independent electronic validation | Complete for implemented descriptors | [Validation](ELECTRONIC_VALIDATION.md), [independent audit](results/evidence_audit.json), [exports](results/electronic_exports.json): 4,126 comparisons over sixty source-seeded GFN2 results; seven canonical exports checked, six accepted and one rejected; analytical/open-shell/unit/tensor/error fixtures |
| 10 Unified features/ensembles | Implemented and exercised | `src/featurization.rs`, native batch/Python tests, [85-request replay](results/portable_replay.json): provenance/units/uncertainty/missingness, same-species/method correspondence and labeled weighting; whole-complex electronics are not silently fragmented by steric selection |
| 11 Applicability domain | Implemented and evaluated | `src/reliability.rs`, independent NumPy covariance checks, [domain results](results/domains.json), [historical extremes](results/historical.json): training-only identity-deduplicated calibration; raw predictions, warnings, abstentions and coverage retained; conditional accuracy does not always improve |
| 12 Statistical stability | Investigated | [Reliability](MODEL_RELIABILITY.md), [model metrics](results/model_metrics_complete.csv): OLS/ridge/elastic net/PLS/Huber/fixed GPR, conditioning, influence/leverage and model disagreement; no calibrated-interval claim |
| 13 Experimental acquisition/protocol | Complete within feasible scope | [Frozen protocol](EXPERIMENTAL_PROTOCOL.md), [amendments](PROTOCOL_AMENDMENTS.md), [original-rate audit](results/original_rate_audit.json): 340 original cells checked, one conflict preserved; inaccessible/unmapped sources excluded |
| 14 Representation comparison | Complete on matched intersections | [Primary results](results/models.json), [ensemble controls](results/ensemble.json): A–F share 390 observations/16 ligands and partitions; G and its controls share 370/15; capacities and missing-structure differences disclosed |
| 15 Validation/leakage control | Complete within feasible scope | [Independent fold audit](results/evidence_audit.json), [scaffold holdout](results/scaffold_sensitivity.json), [fresh refit](results/model_reproduction.json): grouped/nested family, ligand, branching, substrate and scaffold evaluations; 46,800 predictions reproduce exactly. Source transfer is previously exposed; genuinely untouched external testing remains unavailable |
| 16 Hypotheses | Classified without favorable-result selection | [Final report](FINAL_REPORT.md): H1/H3 inconclusive, H2 supported only in the tested series, H4 unsupported, H5 retrospective flagging useful at stated coverage, H6 not evaluable; no predictive association relabeled mechanism |
| 17 Profiling | Complete within available instrumentation | [Profiling](PROFILING_REPORT.md), allocation/Callgrind/preparation/Python/model/QC receipts: stages and timing scopes separated; hardware counters unavailable, modeled instructions explicitly distinguished |
| 18 Optimization | One isolated change accepted | Commit `49dedd72`, exact eighty-row before/after comparison, allocation records and reprofile: WBO token vectors removed, 30/110 allocations saved per free/metal parse; no clear latency improvement claimed and no numerical kernel rewritten |
| 19 Controlled/competitive timing | **Incomplete: quiet-window confirmation and host gate required** | [504-run diagnostic](results/benchmark_analysis.json) preserves every trial but fails quiet endpoints. The [fresh common-grid comparison](results/external_radius_comparison.json) adds twelve passing preflight and 108 passing diagnostic executions; both endpoints fail quiet gates. Neither diagnostics nor functional preflight establishes controlled timing |
| 20 Full engineering/scientific replay | Complete for applicable available checks | [128,021 exact records](results/historical_exact.json), [engineering receipts](results/engineering_validation.json): stable/MSRV 399 default and 403 all-feature tests, 74 Python tests, strict Clippy/rustfmt, cross-compiles, analytical/certified tests and zero Memcheck errors; external-reference discrepancies, possible TLS loss, unavailable Miri/ARM runtime remain explicit |
| 21 Report/reproducibility | Delivered; timing section awaits phase 19 | [Final report](FINAL_REPORT.md), [reproduction](REPRODUCIBILITY.md), [archive inventory](results/archive_manifest.json): source/data hashes, 3,153 portable and 5,517 local diagnostic files, raw outcomes/predictions/calculations/failures, figures, commands and meaningful separate commits |

## Final success criteria

Criteria 1–8 and 10–11 have direct evidence of the requested investigation,
implementation, validation attempts and preservation. Criterion 9 has completed
profiling and a validated allocation optimization; its controlled timing component
is still incomplete. The ultimate scientific question has a bounded answer:
electronic features carry useful predictive information in this selected series,
but general superiority and independent external transfer were not demonstrated.

The only pending user input is the quiet-window choice already requested after
the scientific calculations finished. A response authorizing ordinary-load-only
completion would explicitly change that remaining timing requirement; silence
does not do so. The gate is at most 0.15 busy-core equivalents and 0.05 I/O-wait
cores. No unrelated application will be stopped to manufacture a passing gate.

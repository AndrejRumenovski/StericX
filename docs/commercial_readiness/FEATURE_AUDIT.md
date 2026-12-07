# Feature decisions and production scope

Audit of the frozen `bcc9ab6c` API and its callers, resumed 7 December 2026.
The [declaration ledger](results/feature_declarations.json) assigns a decision to
every one of the 480 baseline public-declaration records; it includes inherited
support types and re-exports. [The frozen signatures](results/baseline_api.json)
and source archive identify their exact meaning. A declaration is not necessarily
a distinct scientific descriptor. The CLI and optional adapters below extend that
ledger to user-visible operations not expressed as Rust `pub` declarations.

Classification: **A** essential production, **B** specialized production,
**C** optional, **D** experimental research, **E** redundant/unnecessary.
Commercial value throughout is a hypothesis, not evidence of paying customers.
Maintenance costs below are relative engineering judgments, not measured staff
hours. Complexity estimates describe algorithms, not runtime guarantees.

## Decisions

| ID | Feature / interfaces | Class and decision | Purpose, mathematical foundation and realistic use |
|---|---|---|---|
| inputs | `Atom`, `Molecule`, `MolecularFrame`, XYZ/V2000 readers, radius lookup, `GeometryError` | A: retain; harden counts | Coordinate/graph input in source order for computational chemists and pipeline developers. Empirical radius tables and Cartesian vectors feed every geometric descriptor. Explicit bonds distinguish graph evidence from distance inference. |
| donor | `DonorTopology`, `detect_trivalent_donor`, neighbor and virtual-center helpers | B: retain with convention warnings | Three-neighbor geometric construction of a virtual coordination center; convenient ligand-library preparation when explicit centers are absent. Not general bond perception or a measured metal location. |
| sterimol | `SterimolCalculator`, sampled L/B1/B5 and dummy-axis methods | A: retain unchanged | Directional axial extent and minimum/maximum transverse support of atomic spheres; molecular shape featurization for catalyst/ligand screening. |
| continuous_sterimol | Continuous-angle Sterimol and `ContinuousSterimolParams` | B: explicit selection | Support-envelope events remove angular discretization for users who need higher geometric precision. No universal floating-point certificate. |
| volume | `BuriedVolumeCalculator`, config/results, explicit frames, total/quadrant/octant finite-grid volumes and extrema | A: retain unchanged | Union occupancy of atom spheres clipped to a reference sphere, with regional counts and percentages; quantify steric access around a declared center. |
| continuous_volume | `ContinuousVolumeMethod`, reference and midpoint-slice integration | B: explicit selection | Chord integration / conservative subdivision; accuracy-cost studies and independent cross-checks. Midpoint estimates and certified bounds are distinct contracts. |
| certified | Certified chord/geometric total, regional and radius-profile integrators, budgets/status/results/prepared frames | A: retain explicit Rust APIs | Bounded continuous union volume for users requiring numerical error control. Analytical cases bypass general integration only when their preconditions are proved. |
| profiles | `VolumeProfile`, `RadiusSample`, molecular/density radius scans | A: retain | Descriptor variation with integration radius at a fixed center. Reuse preparation, preserve requested order and failures; supports screening across spatial scales. |
| pyramidalization | `PyramidalizationCalculator` and results | B: retain | Radhakrishnan pyramidalization measure and geometric angle for trivalent centers; independent geometric value despite weak results in particular predictive studies. |
| coordination | Explicit `MetalComplex`, ligand partitions, selections, frames, distances, angles, bite angles and selected-complex descriptors | A: retain | Vector distances/dot products and explicitly selected union geometry support organometallic analysis. Formal charge/spin and ligand identity are supplied assertions, not inferred chemistry. |
| ensemble | Conformer identity/input/results, statistics, complete/available-case policies, sensitivity and CSV export | A: retain | Arithmetic summaries of the supplied finite ensemble, including population SD, median, extrema and ties; flexible ligand analysis without selecting a hidden best conformer. |
| populations | Energy metadata/units, supplied weights and Boltzmann populations | B: retain with explicit assumptions | Normalized supplied weights or degeneracy-weighted exp(-ΔE/RT), with compatible units/methods. Gibbs free-energy populations require appropriate physical inputs. Electronic/force-field approximations remain explicitly labeled. |
| density | Cube parsing, declared electron density, thresholded density volume | C: explicit use, no new dependency | Integrate occupied grid nodes after declaring field, units and threshold; specialized workflows with external electronic-density calculations. Not interchangeable with hard-sphere volume. |
| electronic | xTB 6.4 artifacts, versioned PySCF export, validation, provenance, units, spin/orbitals, charges, WBO, dipole, polarizability, ECP metadata | A: retain within supported formats | Extract and validate solver-derived quantities; calculate unit conversions, orbital gap and tensor/vector summaries. Complements external quantum solvers; does not solve electronic structure. |
| features | Integrated `FeatureRequest`, `FeatureRow`, extraction/batches, ordered metadata and `FeatureEnsemble` | A: retain; conditional weighting is B/D | Assemble geometric/electronic features with source geometry binding, units, missing values and per-request errors. Unweighted ensemble summaries are A; declared energy-weighting mathematics is B; claims that approximate weights improve reaction prediction are D. |
| python | Python classes, typed outcomes, exceptions, JSON bridge and batch calls | A: retain | Expose the same Rust calculations to chemistry pipelines. GIL release and deterministic batch order have engineering value; no duplicated Python descriptor equations. |
| adapters | RDKit coordinate adapters, NumPy/pandas exports | C: optional imports/extras | Transfer existing conformers/bonds and numerical tables into common scientific workflows. Does not generate or optimize structures. |
| kinetics | `EyringKineticLink`, constants, log/checked rates, product ratios; CLI `simulate` | B: retain small established helper | Transition-state-theory identities under supplied activation free energies, temperature, transmission coefficient and sign conventions. Useful for interpreting externally supplied barriers; not a kinetic network or pathway solver. |
| models | Regression, feature expansion, fitting/selection, training/frozen scoring, portable models, prediction intervals, novelty/domain policies; CLI `fit`, `predict`, `evaluate`, `model`, `screen` | D: gate with `research` | Preserve historical reaction-specific analysis and reproducibility. Standard statistical mathematics does not establish broad chemical prediction or calibrated applicability. |
| reliability | `FeatureDomainModel`, training points, assessments and Python `assess_feature_domain` | D: gate with `research` | Training-only standardized distance, regularized Mahalanobis distance and novelty diagnostics. Retrospective warnings; neither chemical-validity certificates nor calibrated error probabilities. |
| storage | Reaction `.sigpack` v1/v2 records/readers/writers; CLI `parse`, `buried-volume` | D: gate with `research` | Memory-mapped, aligned reaction-study matrices. The packed schema is coupled to the legacy predictive studies; ordinary production descriptors use independent input/output paths. Preserve formats and historical callers. |
| library_cli | CLI `descriptors`, `db build`, `search`, `compare`; CSV/JSON/text exports | A/B: retain | Batch descriptor generation (A), precomputation and standardized descriptive similarity (B). Standardized distance is a descriptive ranking, not a reactivity prediction. |
| profiling | `profiling` feature, timing/allocator probes and profile macros | C: disabled by default | Diagnose costs and regressions with explicit measurement overhead. No scientific descriptor and no customer data telemetry. |
| research_assets | `studies/`, scientific campaign scripts, quantum job controllers, fitted panels, raw datasets, failed/rejected experiments | D: preserve outside production packages | Reproduce scientific evidence and negative findings; external calculation and statistical orchestration are developer/research workflows. No need for a production hosted service. |
| exports | Library module exports and aliases | Inherit target decision | Compatibility paths, not independent scientific features. Keep default legacy Rust exports and expose production targets in lean builds. |

No public feature is classified E merely because it has few callers or did not
improve a reaction model. The sampled, midpoint, reference and geometric kernels
have different accuracy/cost contracts and independent scientific uses; merging
them would hide those distinctions. No justified public deletion was found in
this audit. Research exclusion removes unnecessary production compilation
without deleting evidence or pretending that established statistics are wrong.

## Validation, costs and limitations

| ID | Independent evidence and existing usage | Computational / maintenance cost | Dependencies and limitations | Alternatives / potential value |
|---|---|---|---|---|
| inputs | Rust parser/topology tests; eight independent graph witnesses in `tests/geometry_remediation.rs`; every historical observation lane | Text-linear ingestion; medium maintenance across format edge cases | Rust std + glam; binary32 molecular positions; V2000 only, not V3000; unknown-radius fallback is a convention requiring disclosure | RDKit / Open Babel structure ingestion; native ingestion avoids transport overhead, but broad format conversion remains external |
| donor | `tests/geometry_remediation.rs`, `tests/conformer_descriptors.rs`; Kraken supplied/inferred-topology lanes | Neighbor scan O(n); medium maintenance | glam and shared radii; ambiguous planar sign and tied axes require explicit inputs; inferred topology can disagree | Explicit user frames or toolkit graph perception; convenient when scientifically justified |
| sterimol | Frozen independent geometric references, Kraken/Morfeus/DBSTEP studies; 128,021-output replay protects historical behavior but is not all independent validation | O(n × angular samples) for B1; medium maintenance | glam; sampled phase and directional L conventions, f32 input/results | Morfeus/DBSTEP; inexpensive native geometry features with documented conventions |
| continuous_sterimol | 39 independent high-precision cases in `ultimate_engine`; controlled molecular comparison | More expensive event processing; medium/high maintenance | f64 intermediates; no recovery of absent input precision | Dense angular scans / Morfeus / DBSTEP; reduce sampling bias when worth the cost |
| volume | Independent point predicates, analytical geometry, common-grid competitor controls, regional tests and historical campaigns | Occupancy dominates many workloads; bounded thread-local grid cache; high maintenance | glam/Rayon; finite lattice, scaled empirical radii, hydrogen policy and frame conventions determine outputs | Morfeus/DBSTEP; measured workload-specific throughput advantage, not universal accuracy |
| continuous_volume | 244 original analytical/adversarial observations, including 167 reference results; failed stringent targets retained | Budget-dependent subdivision/slices; high maintenance | std/glam; reference enclosure assumptions vs uncertified midpoint estimate; budget failure is explicit | Independent quadrature/subdivision; validation and accuracy-cost control |
| certified | `tests/certified_*.rs`; 167 analytical enclosures, 1,248 regional integrals / 96 cases, 936 radius integrals; later coordination certificates | Up to requested cell budget; high maintenance | IEEE arithmetic assumptions, represented spheres and transformed frame; bounds do not certify chemical radii or structures; fallback may exhaust budget | Analytical formulas / independent interval integration; transparent numerical uncertainty |
| profiles | `tests/volume_profiles.rs`, `tests/certified_radius_profiles.rs`, independent campaign profiles | Roughly per distinct radius integration; preparation/duplicate reuse for certified profiles; medium maintenance | Same numerical/radius/center assumptions as underlying mode; % occupancy need not be monotone | Repeated Morfeus/DBSTEP calls; reproducible multi-scale features |
| pyramidalization | Independent formula fixtures and Kraken residual audit; geometry regression tests | Constant local geometry; low maintenance | glam; meaningful only for the defined neighbor triad; degenerate coordinates fail | Kraken/reference formula; preserve an established local geometry descriptor |
| coordination | 80 matched geometric comparisons; explicit Ni/Pd cases and `tests/coordination.rs` | Geometry O(n + donor pairs), occupancy dominates; medium/high maintenance | Explicit graph/partition/mapping/provenance; no identification of active catalyst species | Explicit preprocessing with external descriptor tools; less ambiguity in selected-ligand calculations |
| ensemble | `tests/ensemble_statistics.rs`, conformer/population tests, independent replay and Python examples | Stores supplied records/results; linear reductions plus sorting for medians; medium maintenance | serde/CSV/Rayon; complete coverage and atom correspondence matter; not a conformer generator; current file/batch readers are not bounded-memory streams | NumPy/pandas reductions and external conformer workflows; explicit missingness and reproducible aggregation |
| populations | Unit/thermodynamic independent tests and historical population lanes | Stable normalized exponentials O(n); medium maintenance | No extra runtime dependency; method/provenance/temperature assumptions; incomplete ensembles are not equilibrium populations | External free-energy workflows / scientific array reductions; avoids silent uniform or incompatible weights |
| density | DBSTEP density-grid validation, analytical cubes, `tests/density_*.rs` | Memory proportional to node count; parsing/integration proportional to grid size; medium maintenance | serde/glam; only positive isotropic axis-aligned scalar density analysis; explicit threshold and sphere containment | DBSTEP density mode; reuse supported external density files |
| electronic | 4,126 independent comparisons across 60 GFN2 outputs; PySCF export and spin/tensor witnesses; `tests/electronic.rs` | Text/orbital/atom/bond-size parsing; medium/high parser maintenance | serde/serde_json; exact supported versions/export schema only; method-dependent quantities; no general ORCA/Gaussian output parser | cclib / solver-native exports; inexpensive validated extraction rather than rerunning quantum chemistry |
| features | `tests/featurization.rs`, coordinated ensemble checks and Python tests; 85 archived feature-request replays | Sum of selected descriptor costs plus serialization; medium maintenance | Core modules/Rayon/serde; input species/method compatibility and completeness required; predictions are not an output | Custom pipeline assembly / AQME-like workflows; consistent integration and provenance |
| python | 74 historical binding tests, isolated-wheel installations; fresh production/research matrix required by this campaign | JSON materialization/type construction measurable for small tasks; medium maintenance | PyO3 abi3-py311; Python >=3.11,<3.15 declared; no mandatory NumPy/RDKit | Direct Rust/CLI or competing Python packages; fits existing industrial Python pipelines |
| adapters | Python advanced tests and executed notebook | Copies/serializes coordinates/tables; low/medium maintenance | Optional RDKit/NumPy/pandas; not zero-copy coordinate input; atom mappings still user responsibility | Toolkit-native arrays; integration convenience without heavy core dependencies |
| kinetics | `tests/kinetics_remediation.rs`, exact sign/range witnesses and constants | O(1); low maintenance | No external solver; barrier differences cannot supply absolute rates; legacy unchecked API may return NaN/Inf, checked/log variants distinguish errors | Direct Eyring calculation; small scientific helper, no evidence for expanding into simulation infrastructure |
| models | Historical blind holdout, grouped studies, synthetic numerical and domain regressions; negative experiments retained | Fits/resampling/intervals grow with rows, panel and replicates; high maintenance | storage/Rayon/serde; small/narrow chemical data, conditioning, extrapolation and multiplicity limits | scikit-learn / statistical pipelines; research reproducibility only, unverified product demand |
| reliability | Independent NumPy matrix checks and historical extreme predictions; `tests/reliability.rs` | Covariance/inversion roughly O(np²+p³); medium maintenance | models' matrix algebra; thresholds uncalibrated, identity/family labels supplied | Statistical domain diagnostics; experimental warnings only |
| storage | `tests/sigpack_roundtrip.rs`, packed-layout guards and study replays | Linear write / mmap read; medium maintenance including unsafe mmap exposure | bytemuck/memmap2; reaction-specific schema, endianness/alignment/file lifetime constraints | CSV/Arrow/Parquet in surrounding pipelines; preserve compatibility, no new general storage layer |
| library_cli | CLI tests, descriptor parallel-order tests and historical CLI capture | Batch memory proportional to loaded/results count; repeated descriptor cost, CSV/I/O; medium maintenance | clap/CSV/serde/Rayon; current CLI stops on some batch errors and is not the preferred fault-tolerant per-record Python interface | Scripted descriptor tools / database queries; local automation, no cloud account |
| profiling | Existing stage/profiler/allocation tests and Callgrind archives | Instrumentation overhead; low/medium maintenance | Explicit Cargo feature; counters where available, no fabricated cycles/IPC | perf/Valgrind; internal bottleneck evidence |
| research_assets | Prior five campaign reports, seals, scripts and failed-experiment archives | Potentially expensive solver/model work; high research maintenance | Root `pyproject.toml` is tooling, not the product wheel; external solvers/data have separate permissions | Standalone research environments; retained evidence, excluded distribution content |
| exports | Cargo feature builds and API declaration ledger | Negligible runtime; low maintenance | Feature selection controls availability; public compatibility is documented | No competing descriptor; migration stability is the engineering benefit |

Evidence links: [coordination/electronics](../coordination_electronics/FINAL_REPORT.md),
[experimental validation](../experimental_validation/FINAL_REPORT.md),
[occupancy precision](../occupancy_precision/FINAL_REPORT.md),
[ultimate engine](../ultimate_engine/FINAL_REPORT.md),
[predictive chemistry](../predictive_chemistry/FINAL_REPORT.md).
Their historical failures are part of the validation assessment, not erased by
the current feature classification.

Alternative capabilities were checked against official
[Morfeus buried-volume](https://digital-chemistry-laboratory.github.io/morfeus/buried_volume.html)
and [Sterimol](https://digital-chemistry-laboratory.github.io/morfeus/sterimol.html)
documentation, [DBSTEP](https://github.com/patonlab/DBSTEP), and
[RDKit](https://www.rdkit.org/docs/GettingStartedInPython.html) on 7 December 2026.
These establish available alternative workflows, not a matched performance or
quality ranking. Historical benchmark versions remain pinned in their receipts.

## Callers and compatibility

Research callers include `src/commands/{parse,buried_volume,fit,evaluate,model,
predict,screen}.rs`, `tests/{cli_screen,cli_model,screening_regression,
response_convention,model_*,portable_model_format,reliability,sigpack_roundtrip}.rs`,
`examples/profile_predictions.rs`, historical observer crates, campaign scripts,
and the Python domain wrapper/test. They are retained. Cargo target prerequisites
prevent a production-only test invocation from compiling research-only targets;
the complete legacy suite remains required with `--all-features`.

All research controllers and scientific archives stay at their historical paths.
Relocating them would break relative reproducibility paths without improving
the runtime product. Source builds and local distribution candidates select
production features and exclude those assets; see [PRODUCT_BOUNDARY.md](PRODUCT_BOUNDARY.md).
No fitted model or downloaded molecular archive is admitted merely because the
repository can read it. Ownership and redistribution need the separate license audit.

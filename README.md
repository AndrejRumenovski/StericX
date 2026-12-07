# StericX

**A Rust molecular steric-descriptor engine with explicit conformer analysis and
Python bindings.** StericX calculates Sterimol, hard-sphere buried volume and
pyramidalization, and provides a separately defined electron-density-grid
buried-volume mode. Independent comparisons, failed cases and reproducible
inputs accompany the implementation.

The [production boundary](docs/commercial_readiness/PRODUCT_BOUNDARY.md) separates
descriptor calculations from legacy reaction-model research. Production Python
wheels omit research code; `assess_feature_domain` requires an explicit research
build. Rust defaults preserve existing callers; production library integrations
use `default-features = false`. The
[feature audit](docs/commercial_readiness/FEATURE_AUDIT.md) records the purpose,
evidence and limitations of each capability.

The [commercial-readiness assessment](docs/commercial_readiness/FINAL_REPORT.md)
and [production guide](docs/commercial_readiness/PRODUCTION_GUIDE.md) describe the
current local evaluation candidate, executed examples, patched dependencies and
remaining scientific, platform and licensing limitations. Historical performance
and multi-platform release-candidate results below retain their original scope;
they are not universal guarantees or authorization to distribute this candidate.

The [experimental chemistry and certified geometry campaign](docs/experimental_validation/FINAL_REPORT.md)
adds explicit Rust APIs for certified quadrant, octant and radius-profile volumes.
A separately selectable geometric method meets **all eighteen original analytical
stress targets** at unchanged tolerances and budgets. Experimental analysis of
eleven ligands finds a promising ensemble-minimum association with catalytic
selectivity, but **does not confirm a general predictive benefit**. Existing
descriptor defaults and historical outputs remain preserved.

[![CI](https://github.com/AndrejRumenovski/StericX/actions/workflows/ci.yml/badge.svg)](https://github.com/AndrejRumenovski/StericX/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue.svg)](#citation-and-license)

## Install and calculate

The checkout uses Python package version **0.4.0rc1** and Rust crate version
**0.3.0**. Build from source to include the latest engine improvements; the
archived release-candidate artifacts below predate the optimization and certified
regional campaigns. With Python 3.11–3.14 and Rust 1.85 or newer installed:

```bash
python -m pip install ./python
# Optional table and RDKit adapters:
python -m pip install './python[tables,rdkit]'
```

A previously validated Linux x86-64 wheel was built and installed in isolated
Python 3.11, 3.12, 3.13 and 3.14 environments. Each installation passed 71 package tests;
a separate source-archive installation also passed. That candidate's CI passed
all 12 Python-version/OS combinations on Linux x86-64,
Windows x86-64 and macOS arm64, plus source installation. The
[release-candidate audit](docs/validation/dbstep/resolution_release/RELEASE_CANDIDATE.md)
preserves exact artifacts and source identities. The
[unpublished candidate bundle](docs/validation/dbstep/resolution_release/candidate_v1/candidate_artifacts.tar.gz)
contains three platform wheels, a source archive and checksums.

```python
from stericx import Molecule, DescriptorOptions

mol = Molecule.from_file("ligand.xyz")
options = DescriptorOptions(axis="coordination", donor_index=0)
result = mol.descriptors(options)

print(result.sterimol.require())  # L, B1, B5 in Å
print(result.buried_volume.require().summary)  # volume in Å³, fraction in %
print(result.pyramidalization.require())
```

Choose the actual donor index for your geometry; indices are zero-based.
Coordination-axis Sterimol uses the inferred virtual center and the documented
+0.40 Å L correction. Bond-axis calculations require a meaningful attachment
axis. Undefined descriptors return structured errors independently, so a
failure does not silently remove a conformer.

For the standalone CLI:

```bash
cargo build --release --locked --no-default-features --features cli
./target/release/stericx descriptors ligand.xyz --sterimol-axis coordination --format json
./target/release/stericx --help
```

The [retained CLI guide](LEGACY_WORKFLOWS.md) covers database construction,
comparison, batch files and legacy research workflows.

## Conformers are explicit data

```python
from stericx import Ensemble, DescriptorOptions

ensemble = Ensemble.from_sdf("ligands.sdf")
results = ensemble.descriptors(DescriptorOptions(axis="coordination"))

print(results.sterimol_b5.mean)
print(results.sterimol_b5.minimum, results.sterimol_b5.maximum)
print(results.sterimol_b5.standard_deviation)  # population SD, divisor n
print(results.sterimol_b5.median)
print(results.sterimol_b5.boltzmann_mean)  # None without valid energies

for conformer in results.conformers:
    print(conformer.index, conformer.identifier, conformer.sterimol)

results.to_pandas().to_csv("conformers.csv", index=False)
```

Every input record keeps its order, identity, source geometry, properties and
failure status. Supported conformers expose L/B1/B5, total and percent buried
volume, quadrant and octant volumes, and pyramidalization. Regional results
carry their molecular frame; ensemble regional statistics require consistent
explicit atom mapping/connectivity. XYZ files alone do not establish that map.

Statistics describe the supplied finite ensemble. The default requires complete
coverage for each descriptor; an explicitly selected available-case policy
reports the retained subset and population mass. Sensitivity reports include
range, standard deviation and all conformers tied at each extreme. No universal
flexibility score is imposed.

Boltzmann weighting requires explicit comparable energies, units, provenance,
energy kind, temperature, state degeneracy and assumptions. Electronic or
force-field energy weighting is labelled accordingly; it is not silently called
a free-energy population. Missing energies never produce invented uniform
Boltzmann populations. The
[API and mathematical definitions](docs/paton_recommendations/CONFORMER_API.md)
and [executed notebook](python/examples/stericx_research.ipynb) show the complete
workflow, including recorded MMFF energies, RDKit, NumPy/pandas, batch errors and
sensitivity exports.

## Density grids and radius profiles

```python
from stericx import DensityGrid

grid = DensityGrid.from_cube(
    "density.cube",
    field="total_electron_density",
    density_unit="electrons_per_bohr_cubed",
    provenance="Your calculation method, basis, state and source file",
)
profile = grid.buried_volume_scan(
    [2.0, 2.5, 3.0],
    center_angstrom=(0.0, 0.0, 0.0),
    threshold_electrons_per_bohr3=0.0016,
)
```

This scan changes the **sphere radius at a fixed center**. Molecular
`buried_volume_scan` follows the same radius definition. Density occupation is
strictly density > the explicit threshold; volume is occupied-node count times
cell volume. The threshold shown is DBSTEP's documented convention, not a
universal physical constant. Density and hard-sphere volumes are distinct
quantities.

The cube reader preserves origin, vectors, dimensions, atom coordinates and
field declaration. The validated analysis supports positive, axis-aligned,
isotropic scalar density grids. Unsupported orbital/multifield/unit conventions
and spheres extending beyond the supplied grid fail explicitly. No padding or
interpolation is hidden. Read the
[method and limitations](docs/methods/electron_density_buried_volume.md) and
[independent density validation](docs/validation/dbstep/DENSITY_RESULTS.md).

## Explicit continuous methods in Rust

The Rust library also exposes methods for studying continuous geometry:

- `SterimolCalculator::compute_continuous` and `compute_continuous_with_dummy`
  calculate continuous-angle support using f64 intermediates and results.
  They remove angular sampling bias, but do not promise a universal
  floating-point error bound or recover precision absent from input coordinates.
- `BuriedVolumeCalculator::compute_continuous_with_center` supports
  `ContinuousVolumeMethod::MidpointSlices` for chord-based integration and
  `Reference` for conservative volume enclosures under its documented arithmetic
  assumptions. Reference results expose bounds, work and `target_met`; exhausting
  the work budget can leave the requested tolerance unmet.
- `sphere_union_volume_certified` integrates the union of atomic spheres inside
  an integration sphere using adaptive chord bounds and proven smooth-region
  error bounds. `BuriedVolumeCalculator::compute_certified_with_center` applies
  the established molecular radius-scaling and hydrogen conventions. Results
  expose lower/upper bounds, absolute and meaningful relative error bounds, work,
  runtime, status and `target_met`. Always check `target_met` before accepting
  a requested tolerance; budget exhaustion is reported explicitly.
- `sphere_union_volume_certified_geometric` adds analytical proofs for eligible
  sphere unions, exact contact and underflow-scale volumes, falling back to the
  existing certified method when its geometric conditions cannot be proved.
- `sphere_union_volume_certified_regions` returns total, quadrant and octant
  occupied volumes and percentages, with certified bounds and convergence flags.
  `BuriedVolumeCalculator::prepare_certified_frame` exposes the molecular frame
  and local spheres for its `compute_regions` method.
- `sphere_union_volume_certified_radius_profile` and the prepared frame's
  `compute_radius_profile` retain that center/frame across requested radii.
  Geometry preparation is shared; distinct radii receive independent integration
  budgets, and exact duplicate radii reuse their certificates. Absolute occupied
  volume is nondecreasing with radius; buried-volume percentage need not be.

These methods require explicit selection in Rust. Existing CLI/Python defaults
retain their validated finite-grid and sampled-angle behavior. The certificate
concerns exact supplied binary64 coordinates and radii under the documented
IEEE arithmetic assumptions; it does not bound uncertainty in molecular
geometry or atomic radii. A prepared molecular frame certifies its represented
local spheres, not the rounding error of the frame transformation.

In the preceding occupancy campaign, all twelve original molecular cases reach
certified 0.05 Å³ error using 30,609–141,719 XY cells, within the 262,143-cell cap.
All also reach 0.001 Å³
with expanded budgets. On the broader 220-case set, 212 reach 0.05 Å³ within
1,048,575 cells; eight need a larger budget. The
[derivation and Rust example](docs/occupancy_precision/CONTINUOUS_MATHEMATICS.md)
and [validation and accuracy-adjusted timings](docs/occupancy_precision/FINAL_REPORT.md)
retain those results and the original eighteen failed analytical targets.
The new geometric method resolves all eighteen, with all 167 original analytical
reference values enclosed; the [failure analysis](docs/experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md)
explains its scope and fallback conditions.

Independent regional references verify **1,248 integrals across 96 cases**;
radius-profile references verify another **936 integrals**. Four additional
stringent regional requests still exhaust their budgets with valid bounds.
The [regional mathematics](docs/experimental_validation/REGIONAL_MATHEMATICS.md)
and [certified radius profiles](docs/experimental_validation/CERTIFIED_RADIUS_PROFILES.md)
describe normalization, shared work and remaining limits. The earlier
[numerical accuracy report](docs/ultimate_engine/NUMERICAL_ACCURACY.md) retains
the original midpoint/reference and continuous Sterimol validation.
Finer resolution alone is not an error certificate.

## Experimental catalytic selectivity

The [Ni-catalyzed homo-Diels–Alder study](docs/experimental_validation/DATASET_REVIEW.md)
evaluates **11 ligands and 135 published-library conformers** against experimental
enantioselectivity. The primary comparison uses the same four ligand-family
holdouts and equal-capacity models of apparent |ΔΔG|. An ensemble-minimum steric
descriptor gives RMSE **0.389 kcal/mol**, versus **0.850 kcal/mol** for the first
documented conformer. The paired family-bootstrap 95% interval for the RMSE difference
is **[−0.728, +0.044] kcal/mol**, including no improvement.

This is an outcome-aware retrospective study with only four families, not an
untouched prospective test. Stereochemical discrepancies in distributed structures
and missing published conformer energies further limit interpretation. Ensemble
means, multivariate models and separately generated MMFF-weighted ensembles do not
show a general advantage; adding native descriptors to the published steric
reference does not demonstrate extra predictive information. The hypothesis remains
**insufficiently supported**, and association does not establish causation.

The [statistical results](docs/experimental_validation/STATISTICAL_RESULTS.md),
[conformer study](docs/experimental_validation/CONFORMER_STUDY.md) and
[descriptor reproduction](docs/experimental_validation/DESCRIPTOR_REPRODUCTION.md)
retain all models, exclusions, generated-geometry experiments and uncertainty.

## What independent validation establishes

| Evidence | Result and limit |
|---|---|
| Legacy numerical preservation | All 128,021 responses in 13 lanes match the frozen original `c03630cb` exactly, including numerical results, errors and ordering. This establishes unchanged behavior in those lanes, not physical validity. |
| DBSTEP Sterimol, supplied common radii | 61 cases; common signed-L subset maximum error 1.10e-6 Å; B5 maximum 4.27e-7 Å. Default finite-angle B1 maximum difference is 0.01891 Å. Radii and signed/absolute L conventions remain distinct. |
| DBSTEP hard-sphere volume | All 69 cases / 207 frames have identical atomic occupancy masks on the same supplied points; all 138 public volume/percentage comparisons meet the original arithmetic limits. The historical failed lane clipped the sample domain again using a different sphere predicate; its failures remain preserved. |
| Continuous-volume accuracy | 320 comparisons on 20 fixed geometries separate finite-grid semantics from integration error. For ligand 401 at R=2.5 Å, default-grid errors are provably at least 0.034–0.058 Å³ across its three frames. Resolution must be checked for the intended use. |
| DBSTEP density mode | All 12 real-grid/analytic comparisons have identical occupied and sphere node counts; explicit unit conversion and volume checks pass. Grid-resolution error remains separate. |
| Morfeus conformer study | 784 direct conformer fields and 770 ensemble reductions on the fixed 11-ligand/56-conformer study; all comparisons retained. Ensemble treatment is not uniformly superior against historical targets. |
| Thermodynamic populations | Independent high-precision analytical cases cover units, temperature, degeneracy, missing information and extreme energy separation. |

Full residuals, MAE/RMSE/max/median errors, slopes/intercepts and acceptance
policies are in the [DBSTEP reports](docs/validation/dbstep/),
[conformer study](docs/paton_recommendations/) and
[legacy replay receipt](docs/paton_recommendations/validation/final_replay_comparison.json).
The [scientific audit](docs/scientific_accuracy_audit/SCIENTIFIC_ACCURACY_AUDIT.md)
and [remediation](docs/scientific_remediation/SCIENTIFIC_REMEDIATION.md) retain
previous defects, corrections and unfavorable results.

The latest [validation report](docs/experimental_validation/VALIDATION_REPORT.md)
records **385 Rust tests** on both Rust 1.97 and the declared minimum 1.85,
71 fresh Python-binding tests and 156 Python research tests. All 128,021 historical
responses are reproduced exactly. Fresh matched-input Morfeus/DBSTEP checks cover
all 135 experimental conformers. The
[CI compatibility follow-up](docs/experimental_validation/CI_COMPATIBILITY.md)
also passes Rust 1.100 checks and reproduces the archived numerical and statistical
results after a loop-style cleanup.

The preceding [completion audit](docs/occupancy_precision/COMPLETION_AUDIT.md)
retains its 695 exact certificate replays and 369 applicable AArch64/musl tests
under QEMU. Those emulated checks do not establish native ARM performance;
controlled campaign measurements are Linux x86-64. The earlier
[scientific audit](docs/ultimate_engine/SCIENTIFIC_AUDIT.md) and
[validation report](docs/ultimate_engine/VALIDATION_REPORT.md) remain available.
The separately tested R² correction fixes small nonconstant targets without
changing descriptor definitions or chemical constants.

The [DBSTEP root-cause study](docs/validation/dbstep/ROOT_CAUSE_ANALYSIS.md)
documents the corrected comparison, an independently confirmed DBSTEP
numerator/denominator inconsistency, and the approved separate validation lanes.
No Rust scientific output, radius or default setting changed to obtain agreement.

**Direct descriptor agreement and historical Kraken reproduction answer different
questions.** The [Kraken investigation](docs/kraken_residual_forensics/KRAKEN_RESIDUAL_FORENSICS.md)
compares 1,541 ligands and 31,611 available conformers, with complete residuals.
Exact identity with the original historical geometries is established for zero
ligands; historical conformer energies are unavailable. High correlation on
available inputs does not resolve those provenance gaps.

Default geometry kernels retain f32 arithmetic and the 360-direction B1
scan; exact rotational invariance is not claimed for this finite scan. The
lower-level buried-volume library retains its 2.1 Å center-distance default;
the CLI and new descriptor API use 2.28 Å. Regional finite grids and analytic
sphere normalization have documented conventions. No scientific constants were
changed to improve reference agreement.

For hard-sphere volume, `VolumeOptions(density=...)` controls nominal grid-cell
volume in Å³; smaller values generally refine the lattice. It is not an accuracy
tolerance. The [fixed convergence study](docs/validation/dbstep/resolution_analysis/convergence_v2/CONVERGENCE_REPORT.md)
includes analytical errors, independent continuous-volume bounds and all
nonmonotonic refinement steps. Arithmetic agreement on identical nodes does
not establish continuum accuracy.

## Performance and reproducibility

Rust supplies the shared scientific engine; PyO3 binds it without duplicating
chemistry in Python. Independent files use ordered Rayon processing. Performance
claims require fixed geometries/settings, numerical admission and retained raw
samples.

The latest controlled comparison uses the same 10,000-file workload and scientific
settings for baseline `ffc698f4` and the optimized engine. Each configuration retains
one warmup and eight alternating trials per side on an AMD Ryzen 5 5600G
(six physical cores, twelve logical CPUs), with Rust 1.97 portable release builds.
Timing includes process startup, parsing, calculation and output, with warmed
file caches.

| Threads | Fresh baseline files/s | Optimized files/s | Throughput ratio |
|---|---:|---:|---:|
| 1 | 4,490.1 | 6,680.4 | 1.488× |
| 2 | 8,701.9 | 12,766.3 | 1.467× |
| 4 | 16,566.2 | 24,088.5 | 1.454× |
| 6 | 23,411.7 | 34,296.4 | 1.465× |
| 12 | 28,413.9 | 41,926.5 | 1.476× |

At six threads, throughput increases **46.49%**.
The optimized median is 291.576 ms with a 4.185 ms median absolute deviation;
all eight samples are retained. All 630 CLI A/B trials across seven workloads
and five thread counts preserve exact scientific outputs and ordering.
Separate paired kernels improve 2.052× for buried volume, 2.049× for regional
volume, 1.649× for a six-conformer ensemble and 2.317× for radius profiles.

![Controlled throughput and scaling](docs/occupancy_precision/throughput_scaling.svg)

The accepted changes eliminate scalar AVX2 tails on eligible rows, reuse exact
grid-row and regional metadata, and cache multiple radius/density grids within
a per-thread buffer cap. Scalar fallback remains available. At six threads,
median peak RSS rises from 25.076 to 25.766 MiB on the 10,000-file workload.
Parser-only work is essentially unchanged; small startup-dominated requests can
be slower, and twelve threads slow down several small workloads. Hardware
cycles/IPC/cache counters were unavailable; modeled profiler events are labelled
separately. Full distributions, unfavorable trials, memory and limitations are
in the [benchmark tables](docs/occupancy_precision/FINAL_TABLES.md) and
[occupancy profile](docs/occupancy_precision/OCCUPANCY_PROFILE.md).

The subsequent [certified regional/profile diagnostics](docs/experimental_validation/PERFORMANCE.md)
record CPU time, allocations, peak memory, simulated instructions and parallel
scaling under ordinary workstation load. They make no new controlled wall-time
speedup claim; the finite-grid benchmark above remains a separate measurement.

For the original twelve molecules, certified 0.05 Å³ integration takes
11.152–72.662 ms per case; 0.01 Å³ takes 46.410–289.953 ms. These are ranges
of per-case timing medians. The old box method misses even 0.1 Å³ at the tested
1,048,575-box cap, so an equal-target speedup against it is undefined. Faster
midpoint estimates remain uncertified. The
[accuracy-versus-cost frontier](docs/occupancy_precision/accuracy_cost_pareto.svg)
keeps these accuracy classes separate.

[Latest competitive comparisons](docs/occupancy_precision/FINAL_REPORT.md#competitive-results)
cover admitted finite-grid volume, regional, radius-profile and conformer
workflows; DBSTEP explicitly uses a common-grid adapter. Its default lattice
is a different numerical definition. No equivalent external certified-volume
comparison is claimed. In the
[earlier twelve-molecule Sterimol experiment](docs/ultimate_engine/COMPETITIVE_BENCHMARKS.md),
Morfeus and DBSTEP each miss the prospectively fixed accuracy target on one B1
value, so no equal-accuracy speed ratio is claimed for those methods. These
results do not establish universal accuracy or fastest-engine status.

The [previous engine campaign](docs/ultimate_engine/FINAL_REPORT.md) retains its
23,783.8 files/s six-thread result and 2.116× improvement over its own baseline.
That historical measurement is not the denominator for the latest comparison.
The [historical controlled report](docs/validation/dbstep/resolution_performance/PERFORMANCE.md)
retains the earlier 10,774 files/s result, all 504 native attempts and 96 Python
timing blocks. It is not the baseline for the final comparison above. The
[earlier Paton report](docs/paton_recommendations/performance/PERFORMANCE.md)
retains the original extension comparison and I/O-contention study.

The earlier [Morfeus benchmark](docs/benchmarks/morfeus_current/BENCHMARK.md)
is scoped to nine finite-grid volume outputs on 56 repeated geometries. Its
reported speedups do not establish an all-descriptor or universal speed ratio.
The [optimization report](docs/performance/SCIENTIFICALLY_EXACT_OPTIMIZATION.md)
retains accepted and rejected changes.

Start with the [experimental chemistry and geometry report](docs/experimental_validation/FINAL_REPORT.md),
[reproducible data and replay instructions](docs/experimental_validation/REPRODUCIBILITY.md),
[occupancy and precision report](docs/occupancy_precision/FINAL_REPORT.md),
[controlled benchmark reproduction](docs/occupancy_precision/REPRODUCIBILITY.md),
[DBSTEP resolution and release audit](docs/validation/dbstep/FINAL_RESOLUTION.md),
[original implementation report](docs/paton_recommendations/FINAL_REPORT.md),
[complete scientific validation](docs/paton_recommendations/SCIENTIFIC_VALIDATION.md),
[research examples](python/examples/README.md), and
[scientific replay instructions](docs/scientific_remediation/REPRODUCE.md).
Legacy reaction modelling remains experimental: unfavorable validation, failed
folds and missing prospective outcomes are preserved. Descriptor validation does
not establish catalyst-prediction accuracy.

## Citation and license

Cite original reference methods and datasets when used: the
[Kraken platform](https://doi.org/10.1021/jacs.1c09718),
[Ni-hDA experimental dataset and correction](docs/experimental_validation/DATASET_REVIEW.md),
[Morfeus](https://github.com/digital-chemistry-laboratory/morfeus), and
[DBSTEP](https://github.com/patonlab/DBSTEP). Density-method primary references
are listed in the [method document](docs/methods/electron_density_buried_volume.md).
StericX citation metadata is in [CITATION.cff](CITATION.cff); the existing
[0.3.0 archive](https://doi.org/10.5281/zenodo.22309199) predates these development
extensions. No new archived release is implied.

Licensed under [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT), at your option.
Third-party fixtures retain their source licenses and provenance.

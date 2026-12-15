# StericX

[![CI](https://github.com/AndrejRumenovski/StericX/actions/workflows/ci.yml/badge.svg)](https://github.com/AndrejRumenovski/StericX/actions/workflows/ci.yml)
[![Python wheels](https://github.com/AndrejRumenovski/StericX/actions/workflows/python-wheels.yml/badge.svg)](https://github.com/AndrejRumenovski/StericX/actions/workflows/python-wheels.yml)
[![License](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue.svg)](#citation-and-license)

**StericX computes molecular descriptors locally through Python, Rust and a command-line interface.**
Start with prepared 3D structures to measure ligand shape, quantify steric
crowding around a metal, compare conformers or build a feature table. You can
also extract electronic properties from supported calculations you have already run.

[Quick start](#install-and-calculate) · [Scientific conventions](#scientific-conventions) ·
[Validation](#what-independent-validation-establishes) · [Benchmarks](#performance-and-reproducibility) ·
[Technical review](docs/pilot_qualification/TECHNICAL_DUE_DILIGENCE.md)

> **December 15, 2026 · Technically pilot-prepared, legal/customer gates pending.**
> The [qualification report](docs/pilot_qualification/FINAL_REPORT.md) covers a
> controlled Linux x86-64 workflow. The restricted evaluation archive is local
> and **not cleared for external distribution**. Legal review, external
> scientific review and customer acceptance remain open. The source licenses
> are unchanged.

## Choose an interface

| Task | Entry point | What to supply |
|---|---|---|
| Screen ligand files | CLI `descriptors`, Python `Molecule` or `calculate_files` | XYZ or V2000 SDF/MOL, donor and Sterimol axis |
| Compare conformers | Python `Ensemble`, Rust `ensemble` | Ordered structures of one species, atom mapping and optional weights or energies |
| Describe a metal complex | Python `molecular_features`, Rust `featurization` | Metal, charge, multiplicity, ligand partition, donors, atom selection and frame |
| Bound continuous occupied volume | Rust sphere-union methods or integrated feature requests | Spheres or mapped geometry, absolute tolerance, cell budget and optional profile radii |
| Read saved electronic results | Integrated features or Rust `electronic` | GFN2-xTB 6.4.0 artifacts or a canonical PySCF schema 1 export bound to the exact XYZ |
| Stream a library to a table | [Local benchmark and CSV tools](docs/pilot_qualification/kit/) | One complete feature request per JSON line, explicit settings and a private output directory |

See the [supported scope](docs/pilot_qualification/SUPPORTED_SCOPE.md) for
limits by interface and the [API contract](docs/commercial_readiness/API_CONTRACT.md)
for schemas, units and failure handling. StericX runs no quantum solver.
Reaction models and applicability diagnostics remain experimental.

## Install and calculate

Run the examples from the repository root in a Linux shell. The checkout uses
Rust crate **`steric_x` 0.3.0** and Python package **`stericx` 0.4.0rc1**.
Building from source requires Rust **1.85 or newer**, a linker and access to
the build dependencies or a populated cache. Either interface works independently.

### Command line

Build the descriptor CLI and calculate an [idealized PH₃ geometry](docs/commercial_readiness/evaluation/data/ph3.xyz)
included in the checkout.

```bash
cargo build --release --locked --no-default-features --features cli
./target/release/stericx descriptors docs/commercial_readiness/evaluation/data/ph3.xyz \
  --donor-index 0 --sterimol-axis coordination --format json
```

The CLI also accepts multiple paths and supports text and CSV output.
Use `./target/release/stericx descriptors --help` for settings. The
[CLI guide](LEGACY_WORKFLOWS.md) also covers historical workflows that require
a research build.

### Python

Use standard CPython **3.11–3.14** with `venv` and `pip`. Keep the environment
active for the remaining examples. The temporary directory also keeps generated
examples and reports outside the checkout.

```bash
work=$(mktemp -d)
python3 -m venv "$work/venv"
. "$work/venv/bin/activate"
python -m pip install ./python
```

The installed core has no required third-party Python runtime packages.
For NumPy, pandas and RDKit adapters, install `python -m pip install './python[tables,rdkit]'`.

```python
from stericx import DescriptorOptions, Molecule

mol = Molecule.from_file("docs/commercial_readiness/evaluation/data/ph3.xyz")
result = mol.descriptors(DescriptorOptions(donor_index=0, axis="coordination"))
shape = result.sterimol.require()
volume = result.buried_volume.require().summary
print(f"L {shape.l:.2f} Å   B1 {shape.b1:.2f} Å   B5 {shape.b5:.2f} Å")
print(
    f"Occupied {volume.buried_volume:.5f} Å³   Buried {volume.percent_buried_volume:.5f}%"
)
```

Both examples give the following rounded values on the tested host.

| L | B1 | B5 | Occupied volume | Buried volume |
|---:|---:|---:|---:|---:|
| 4.48 Å | 1.85 Å | 2.50 Å | 31.93721 Å³ | 17.78297% |

Here the axis points from the virtual metal to phosphorus. The default bond
axis points from the donor to a substituent. Each Python descriptor, including
pyramidalization for a trivalent donor, has its own outcome. Use `.require()`
to raise on failure or inspect `.successful` and `.error` to retain partial results.

### Rust

Build the library with `cargo build --release --locked --no-default-features`.
For a local dependency, set `steric_x = { path = "../StericX", default-features = false }`
in your Cargo manifest and adjust the path. The [default features](Cargo.toml)
retain `cli` and `research` for existing callers. The normal Python build
disables both. Its `assess_feature_domain` function raises `NotImplementedError`
unless built with `research`. See the [build variants](docs/commercial_readiness/PRODUCT_BOUNDARY.md).
Generate the local Rust API reference with `cargo doc --locked --no-default-features --no-deps`.

## Scientific conventions

Keep coordinates, atom order, topology and settings with every result.
A changed frame, hydrogen policy or radius table can change the answer even
when the XYZ file is identical.

| Setting | Convention |
|---|---|
| Geometry | Å and zero-based source indices. XYZ carries no bonds. Prefer verified connectivity when close contacts make bond inference ambiguous. |
| Sterimol | Default donor P and bond axis. Directional raw L = max(z + r). High-level coordination L adds 0.40 Å. Integrated features report raw L. B5 uses maximum radial extent. B1 samples 360 transverse directions by default. H is included and radii are unscaled. |
| Hard-sphere volume | Sphere radius 3.5 Å, nominal cell volume 0.01 Å³ per point, radii scaled by 1.17 and H excluded. Grid density controls sampling. It gives no bound on continuum error. |
| Virtual center | CLI `descriptors` and Python `DescriptorOptions` use 2.28 Å. Rust `BuriedVolumeConfig::default()` uses 2.1 Å. An explicit metal center uses the supplied coordinates. |
| Regions | The ligand descriptor summary uses three donor-plane orientations. Integrated requests select one frame. Keep its axes when comparing quadrants and octants. |
| Radii | Tabulated for H, B, C, N, O, F, Si, P, S, Cl, Br and I. Other labels can receive unvalidated fallback radii. The explicit metal API excludes the central metal from occupancy. |

Read the [scientific specification](docs/commercial_readiness/SCIENTIFIC_SPECIFICATION.md)
for equations, constants and rejection conditions. The
[discrepancy report](docs/pilot_qualification/SCIENTIFIC_ASSURANCE.md) shows
how to reproduce convention differences before comparing packages.

## Conformers and metal-centered features

These examples use the checkout's [synthetic input generator](docs/commercial_readiness/evaluation/synthetic_inputs.py).
The generated structures exercise the software without requiring a research dataset.

```bash
export PYTHONPATH="$PWD/docs/commercial_readiness/evaluation"
```

```python
from stericx import DescriptorOptions, Ensemble, SuppliedWeights, molecular_features
from synthetic_inputs import free_request, metal_request

first = free_request()["xyz"]
second = first.replace("1.50000000", "1.60000000")
ensemble = Ensemble.from_xyz_string(first + second)
stats = ensemble.descriptors(
    DescriptorOptions(donor_index=0, reference_index=1),
    population=SuppliedWeights((1.0, 3.0), "Illustrative weights only"),
)
print(stats.sterimol_l.mean, stats.sterimol_l.weighted_mean)

for response in molecular_features([free_request(), metal_request()], threads=2):
    if "Err" in response:
        print(response["Err"])
        continue
    row = response["Ok"]
    print(row["identity"], row["features"]["steric.grid_vbur"])
```

Ensemble summaries use the supplied conformers, population standard deviation
and complete coverage by default. Boltzmann means require comparable energies,
units, provenance, temperature, degeneracies and assumptions. Keep missing values
and retained population mass visible. The [conformer API](docs/paton_recommendations/CONFORMER_API.md)
explains the weighting policies and requirements for regional statistics.
Use `stats.to_numpy()` or `stats.to_pandas()` with the optional table dependencies.
The [worked notebook](python/examples/stericx_research.ipynb) includes RDKit
import, energy provenance and conformer sensitivity analysis.

The metal example declares a hypothetical square-planar Pd complex. Its four
donors lie 2 Å from the metal at 90° or 180° to each other. The
[executable examples](docs/commercial_readiness/evaluation/examples.py) check
these values, file-batch recovery, a saved PH₃ electronic result and a numerical
feature matrix. Preserve exact XYZ bytes for electronic identity checks. A missing
property remains null. Raw ORCA output is unsupported.

## Continuous volumes and radius profiles

For a calculation that needs an absolute numerical error bound, request a
certificate explicitly. This example deliberately uses a small work budget
to show how to detect a missed target.

```python
from stericx import molecular_features
from synthetic_inputs import free_request

request = free_request()
request["certified"] = {"absolute_tolerance": 1e-8, "max_cells": 4}
response = molecular_features([request], threads=1)[0]
if "Err" in response:
    raise ValueError(response["Err"])
certificate = response["Ok"]["certified"]
total = certificate["total"]
print(total["lower_bound_angstrom3"], total["upper_bound_angstrom3"])
if not certificate["target_met"]:
    print(certificate["status"])  # cell_budget_exhausted
```

A successful request can return valid bounds with **`target_met = false`**.
Check every required region and radius before accepting a result. Certificates
bound the represented binary64 spheres under the documented arithmetic
assumptions. Coordinate uncertainty, radii selection and frame transformation
rounding remain outside the bound.

- Rust [continuous methods](docs/occupancy_precision/CONTINUOUS_MATHEMATICS.md)
  include continuous-angle Sterimol and certified sphere-union integration.
  Continuous Sterimol and midpoint volume estimates carry no general error certificate.
- The [geometric method](docs/experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md)
  `sphere_union_volume_certified_geometric` handles eligible total-volume cases
  analytically. The [regional method](docs/experimental_validation/REGIONAL_MATHEMATICS.md)
  `sphere_union_volume_certified_regions` reports total, quadrant and octant bounds.
- [Radius profiles](docs/experimental_validation/CERTIFIED_RADIUS_PROFILES.md)
  vary sphere radius at a fixed center and frame. Each distinct radius receives
  its own budget. Duplicate radii reuse results in input order. Occupied volume
  is nondecreasing with radius, while its percentage can fall. Use
  `sphere_union_volume_certified_radius_profile` in Rust or set `profile_radii`
  on a certified feature request.
- [Electron-density grids](docs/methods/electron_density_buried_volume.md) use
  a separate thresholded node count on supported scalar Cube files. The
  [density checks](docs/validation/dbstep/DENSITY_RESULTS.md) apply to that
  quadrature. Agree on units, field, threshold and grid coverage before use.

## Run validation and benchmarks locally

Use the active Python environment and CLI from the quick start. The checkout
stores the evaluation helpers and the pilot scripts in separate directories.
Run without Python optimization flags so the checks stay active.

```bash
export PYTHONPATH="$PWD/docs/commercial_readiness/evaluation"
kit=docs/pilot_qualification/kit
run=$(mktemp -d)
python "$kit/validate.py" "$run/validation"
python "$kit/workflow_test.py" ./target/release/stericx "$run/recovery"
python "$PYTHONPATH/synthetic_inputs.py" "$run/input.jsonl" --calculations 100
python "$kit/benchmark.py" "$run/input.jsonl" "$run/base" --threads 1 --batch 32
python "$kit/benchmark.py" "$run/input.jsonl" "$run/replay" --threads 2 --batch 32 \
  --against "$run/base"
python "$kit/table.py" "$run/replay/results.jsonl" "$run/features.csv"
echo "Results in $run"
```

- Open `validation/validation.json` to see successful checks, expected errors,
  known convention differences and the deliberately missed tolerance.
  The [review guide](docs/pilot_qualification/INDEPENDENT_EVALUATION.md) explains each category.
- Inspect `replay/report.json` for completion, counts, differences, throughput,
  peak RSS, batch latency and hashes. The example repeats five geometries.
  The replay reads a baseline and checks scientific fields in order. Measure
  speed separately without `--against`.
- Replace the synthetic input with local requests using the
  [integration guide](docs/pilot_qualification/INTEGRATION_GUIDE.md).
  The runner isolates malformed records, including duplicate JSON keys and
  excessive nesting. Exit code 3 flags an empty input, an error, unmet precision
  or a comparison difference. Keep the JSONL results alongside the CSV so
  missing fields, errors and provenance remain available.
- For optional Morfeus and DBSTEP comparisons, follow the
  [benchmark protocol](docs/pilot_qualification/BENCHMARK_PROTOCOL.md).
  Match coordinates, selections, radii, hydrogen handling, frames, lattices,
  outputs and worker counts before interpreting a difference.

## What independent validation establishes

The December 15 checks use internal tests, analytical references and other
implementations. They provide reproducible evidence within the tested cases.
External scientific certification remains outstanding.

| Evidence | Observed result |
|---|---|
| [Historical replay](docs/pilot_qualification/results/exact.json) | **128,021** outputs across 13 groups matched exactly, including prior errors, ordering and serialized floating-point values. |
| [Rust and Python tests](docs/pilot_qualification/results/checks.json) | **418** Rust tests across all features and targets on Rust 1.97.0. The overlapping library-only and production CLI configurations passed 144 and 182 respectively. Rust 1.85.0 passed the 182 CLI tests and a binding build check. Each production and research wheel passed **74** binding tests on CPython 3.12.13. The final production wheel repeated all 74. |
| [Rational geometry](tests/numerical_assurance.rs) | 256 cases across three methods gave **768** enclosures. |
| [Regions](docs/pilot_qualification/results/regions.json) and [profiles](docs/pilot_qualification/results/profiles.json) | **1,248** analytical regional integrals across 96 cases and **936** profile integrals across 24 profiles. All tested enclosures were valid. Four regional tolerance requests remain unmet. |
| [Electronic extraction](docs/pilot_qualification/results/comparisons.json) | **4,126** comparisons against original arrays from 60 xTB results. Maximum absolute feature difference was about 4.44 × 10⁻¹⁶. [Integrated replay](docs/pilot_qualification/results/portable.json) matched 85 scientific responses, including a rejection. |
| [Reference comparisons](docs/pilot_qualification/results/comparisons.json) | 56 geometries × five worker counts × three tools gave 840 ordered results matching their respective frozen references. A separate one-worker check passed 11 grid percentages at a provisional 0.001 percentage-point threshold. |

**Limits that affect interpretation**

- [Eight topology disagreements](tests/geometry_remediation.rs) reproduce when
  close contacts add a fourth inferred neighbor. Explicit three-neighbor
  connectivity avoids those failures. Use verified bonds for comparable cases.
- [Sterimol comparisons](docs/pilot_qualification/SCIENTIFIC_ASSURANCE.md)
  retain one Morfeus and one DBSTEP B1 miss at the 0.01 Å criterion.
  Sampling phase matters. Signed and absolute axial projections also give
  different L values for atoms behind the origin.
- The [precision replay](docs/pilot_qualification/results/limits.json) met all
  18 historical **total** targets with the geometric method. Four **regional**
  requests at 10⁻⁸ Å³ exhausted their budgets. Even 1,048,576 cells left a
  total absolute error bound of about 0.000273483 Å³ on that stress geometry.
- [Common-node occupancy](docs/validation/dbstep/ROOT_CAUSE_ANALYSIS.md) and
  [grid convergence](docs/validation/dbstep/resolution_analysis/convergence_v2/CONVERGENCE_REPORT.md)
  answer different questions. Agreement on sampled points leaves continuum
  integration error. The [full discrepancy register](docs/commercial_readiness/REFERENCE_DISCREPANCIES.md)
  retains earlier failures and convention differences.

## Performance and reproducibility

The latest controlled results come from [December 7, 2026](docs/coordination_electronics/PROFILING_REPORT.md)
on an AMD Ryzen 5 5600G. The CLI workload and the matched radius-profile
comparison measure different operations.

| Controlled workload | Result |
|---|---:|
| [Whole CLI process](docs/coordination_electronics/results/benchmark_controlled_20261207.json), 10,000 legacy calculations, six threads | **34,106.1 files/s** |
| [Warm Morfeus workflow time / Rust time](docs/coordination_electronics/results/external_radius_controlled_20261207.json), six workers | **110.67×** |
| [Warm DBSTEP occupancy-kernel workflow time / Rust time](docs/coordination_electronics/results/external_radius_controlled_20261207.json), six workers | **99.99×** |

The timed comparison used 12 conformers, three orientations and sphere radii
of 2.5, 3.5 and 4.5 Å with density scaled to radius. DBSTEP received shared
points through its occupancy kernel. These ratios apply only to that warmed
finite-grid workflow. They cannot predict the speed of a full chemistry pipeline,
a default DBSTEP invocation or certified integration.

On December 15 the [host check](docs/pilot_qualification/results/comparisons.json)
measured 0.274 busy and 0.107 I/O-wait core equivalents, above the respective
0.15 and 0.05 limits. Controlled timing stopped before sampling.

The [one-thread Python run](docs/pilot_qualification/results/mixed1.json)
processed 10,000 requests in batches of 32 at approximately **4,535 records/s**,
including JSONL input and output after imports. It repeated five synthetic
structures. A [four-thread replay](docs/pilot_qualification/results/mixed4.json)
produced the same output hash with a different batch size and extra comparison
work. These are ordinary-host diagnostics. See the [profiling history](docs/commercial_readiness/INDUSTRIAL_BENCHMARKS.md)
and [earlier optimization trials](docs/occupancy_precision/FINAL_TABLES.md)
for workload definitions, memory costs and unfavorable results.

## Platform, reliability and privacy

- **Tested host.** Ubuntu 26.04.1 LTS x86-64, glibc 2.43, Rust 1.97.0 release
  artifacts. The [platform report](docs/pilot_qualification/PLATFORM_QUALIFICATION.md)
  covers runtime AVX2/POPCNT dispatch and scalar checks. The tested wheel tag
  was `cp311-abi3-manylinux_2_35_x86_64`. Other Linux images, Windows, macOS
  and ARM require separate runtime qualification for this build.
- **Offline operation.** [Installation, local checks and removal](docs/pilot_qualification/results/package.json)
  succeeded on standard CPython 3.11.15, 3.12.13, 3.13.14 and 3.14.4.
  Traced runs showed no Internet calls. The [offline instructions](docs/pilot_qualification/INSTALL.md)
  assume an already provisioned local kit. A fresh source build may fetch dependencies.
- **Sustained processing.** An [initial 150-second run](docs/pilot_qualification/results/stress.json)
  covered 1,047,816 repeated records. The [final wheel](docs/pilot_qualification/results/final_stress.json)
  processed 628,936 records in 90 seconds, including 89,848 intentional errors.
  Neither run showed unexpected outcomes. Final peak parent RSS was 72,548,352 bytes.
  The [reliability report](docs/pilot_qualification/RELIABILITY_REPORT.md)
  covers interruptions, file limits, allocator growth and recovery.
- **Security.** The [December 15 review](docs/pilot_qualification/SECURITY_QUALIFICATION.md)
  found no listed vulnerabilities in the scanned production locks. It records
  506,015 ASan fuzz iterations, four targeted Miri tests and Memcheck results.
  Run under an unprivileged account with bounded work and private paths.
  The tools do not provide a sandbox for hostile inputs.
- **Data handling.** Calculations require no account, telemetry or structure
  upload. Reports can retain paths, settings, identities and electronic data.
  Apply the [privacy guidance](docs/pilot_qualification/DATA_PRIVACY.md) to
  inputs, logs, outputs, caches and temporary files.

Before a pilot, agree on reference calculations, numerical thresholds, resource
limits and acceptance criteria using the [pilot protocol](docs/pilot_qualification/PILOT_PROTOCOL.md).
The [support policy](docs/pilot_qualification/SUPPORT_POLICY.md) and
[workflow value model](docs/pilot_qualification/CUSTOMER_VALUE_MODEL.md)
describe the proposed support scope and how to estimate end-to-end savings from local measurements.

## Experimental catalytic selectivity

The retrospective [nickel-catalyzed homo-Diels–Alder study](docs/experimental_validation/DATASET_REVIEW.md)
used 11 ligands and 135 conformers. Across four ligand-family holdouts, the
ensemble-minimum descriptor gave an RMSE of 0.389 kcal/mol for apparent |ΔΔG|,
compared with 0.850 kcal/mol for the first documented conformer. The paired
family-bootstrap 95% interval for the difference was **[−0.728, +0.044] kcal/mol**.
It includes zero. Missing historical energies, stereochemical discrepancies
and the small number of families limit the conclusion.

The [statistical results](docs/experimental_validation/STATISTICAL_RESULTS.md),
[Kraken investigation](docs/kraken_residual_forensics/KRAKEN_RESIDUAL_FORENSICS.md),
[predictive study](docs/predictive_chemistry/FINAL_REPORT.md) and
[coordination and electronics study](docs/coordination_electronics/FINAL_REPORT.md)
preserve exclusions, negative findings and failed calculations. Descriptor
validation does not establish general catalytic selectivity prediction.

## Citation and license

Cite StericX using [CITATION.cff](CITATION.cff) and identify the commit or
artifact used. The [v0.3.0 archive](https://doi.org/10.5281/zenodo.22309199)
predates the pilot work. Cite the relevant original methods and datasets,
including [Kraken](https://doi.org/10.1021/jacs.1c09718),
[the Ni-hDA study and correction](docs/experimental_validation/DATASET_REVIEW.md),
[Morfeus](https://github.com/digital-chemistry-laboratory/morfeus) and
[DBSTEP](https://github.com/patonlab/DBSTEP), when used.

StericX source is licensed under [MIT](LICENSE-MIT) **OR**
[Apache-2.0](LICENSE-APACHE), at your option. Third-party components and
datasets retain their own terms. See the [notices](THIRD_PARTY_NOTICES.txt),
[component inventory](docs/pilot_qualification/results/sbom.json),
[redistribution matrix](docs/pilot_qualification/REDISTRIBUTION_MATRIX.md)
and [legal review brief](docs/pilot_qualification/LEGAL_REVIEW_BRIEF.md).

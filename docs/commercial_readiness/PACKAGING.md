# Local packaging evidence

Nothing from this campaign is published or externally distributed. Local wheels
and the explicit-allowlist evaluation bundle are engineering artifacts, not legal
clearance. The licensing/ownership/data audit and remaining reliability checks
govern any eventual distribution decision.

## Corrected wheel contents

Inspection of initial working-tree wheels found copied Python `__pycache__`
files and missing bundled license texts. `python/pyproject.toml` now excludes
bytecode/caches and declares project-relative license files. The two StericX
license texts in `python/` are exact copies of the existing root files; no terms
or copyright statements changed. The root crate includes its generated
third-party notice file.

`collect_licenses.py` reads both locked Cargo graphs offline, including optional
and target-specific dependencies. It preserves each cached package's declared
license and discovered license/copying/copyright/notice files, with hashes.
The report covers 51 unique external packages: 43 in the root graph and 35 in
the Python graph, with overlap. Some are build-only or optional; listing a notice
does not assert that every binary contains that component. Native compiled
dependency counts differ; see [CONSOLIDATION.md](CONSOLIDATION.md).

The [license inventory](results/dependency_licenses.json) is an evidence input,
not a legal opinion. `unicode-ident` declares an additional Unicode-3.0 obligation,
`target-lexicon` includes the LLVM exception, and dual-license alternatives must
not be collapsed into a fabricated uniform license. Original texts are retained
rather than selecting a licensing option for the user. Copies/notices are needed
under the existing [MIT terms](https://opensource.org/license/mit) and applicable
[Apache redistribution terms](https://www.apache.org/licenses/LICENSE-2.0.html).
Their inclusion does not establish contributor ownership or dataset rights.

The clean production wheel contains only:

- `stericx/__init__.py`, `_types.py`, `py.typed` and the native extension.
- Python distribution metadata and its file-integrity record.
- The two existing StericX license texts and third-party notices.
- Maturin's CycloneDX dependency SBOM.

No molecular fixture, research archive, test suite or cached bytecode is inside
that wheel. The installed package calculates descriptors without optional
NumPy/pandas/RDKit packages. Source-distribution policy still requires a
separate audit because tests and their datasets are currently included there.

## Reproduce locally

Use distinct output directories because production and research variants have
the same package version and wheel filename. With cached dependencies:

```bash
python3 docs/commercial_readiness/collect_licenses.py
cd python
maturin build --release --locked --offline --out ../LOCAL_WHEELS/production
maturin build --release --locked --offline --features research --out ../LOCAL_WHEELS/research
```

Maturin's [configuration reference](https://www.maturin.rs/config.html) documents
the exclusion rules. Local validation used Maturin 1.16.0, abi3-py311, a Linux
x86-64 host and Python 3.12.13 test environments. The resulting wheel tag is
`manylinux_2_35_x86_64`; this host-built wheel does not claim older glibc support.

Install the chosen wheel into a new environment with `pip install --no-index
--no-deps PATH_TO_WHEEL`. No solver or hosted account is required for geometric
computation. Optional adapters need their own wheels/dependency licenses for
offline installation. Uninstall with `pip uninstall stericx`, or remove the
dedicated environment created for the evaluation.

`validate_wheels.py` refuses to reuse an environment. It verifies archive
contents, byte-identical license copies, the SBOM, installed import provenance,
zero-heavy-dependency execution and the complete binding suite after installing
optional test dependencies from cache. Use `production --run-name production_clean`
or `research --run-name research_clean` for the recorded layouts, with fresh names
for subsequent runs. It requires local cached uv/Python/build tools; it does not
download missing dependencies.

Clean-wheel hashes, members and installed versions are in
[production validation](results/production_clean_wheel_validation.json) and
[research validation](results/research_clean_wheel_validation.json). Earlier
diagnostic artifacts remain preserved. Increased package size from required
attribution is an accepted compliance cost.

## Current clean-source evaluation candidate

Later security work updates serde_json to 1.0.157 and PyO3 to 0.29.0. The original
clean-wheel receipts above remain historical. The current separately restored
source commit is `4af3fd3e`; [clean reproduction](results/clean_reproduction_receipt.json)
records 26 successful offline commands and six examples/eight adversarial
workflows on each of Python 3.11–3.14. Its rebuilt wheel also passes the complete
74-test binding suite on Python 3.12. Required test packages were absent from the
task-specific cache; the explicit offline retry using the existing user cache
passes. No download was silently substituted for an offline check.

The clean rebuilt wheel is **969,103 bytes**, SHA-256
`2b9ef8e58c08d33cfea474a591ff91410fb867cab92b997dac7198077d4d6430`.
Its native extension differs in bytes from the earlier working-tree build;
reproducible functionality is established by tests, not a false bit-reproducible
binary claim. Build paths/SBOM metadata and compiler/build context are retained.

`build_evaluation_package.py NEW_DIRECTORY` creates a local Linux evaluation
archive using explicit filenames. It includes the clean-built CLI/wheel, existing
licenses and notices, original synthetic examples and saved PH3 calculation,
the bounded evaluation runner, adversarial checks, selected production documents,
source provenance and a hash manifest. The wheel contains its CycloneDX SBOM.
The builder extracts the archive into a new directory, verifies every listed
hash, installs the bundled wheel offline into a fresh environment, executes the
examples/adversarial checks and a 100-record report, and runs the bundled CLI.
The final `results/evaluation_package.json` receipt identifies its archive and
successful checks; the archive remains under `.stericx/commercial_readiness/`.

Historical molecular/test datasets, research archives, external solvers, optional
scientific Python environments and unrelated media are excluded. Documentation
links to full historical evidence refer to the repository at recorded commits;
that evidence is not thereby redistributed. The restored clean-test checkout
contains a 56-file historical corpus required by one original library test and
is explicitly **not** the evaluation package.

The native Rust library is integration-tested from source with defaults disabled.
Generic Cargo/sdist redistribution remains blocked by ownership/test-asset review;
this campaign does not silently change source-package licensing. No container,
hosted service or license-enforcement infrastructure is necessary for the local
evaluation. Platform runtime requirements, installation and uninstallation are
in the bundled guide and README.

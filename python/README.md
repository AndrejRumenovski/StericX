# StericX Python development package

StericX **0.4.0rc1** exposes the Rust descriptor engine to CPython 3.11–3.14.
From the repository root with Rust 1.85 or newer, use
`python -m pip install ./python` in a virtual environment or build a local wheel
with `maturin build --release --locked --manifest-path python/Cargo.toml`.
The installed package has no required third-party Python runtime dependencies.

Production wheels include the descriptor engine without legacy reaction models,
CLI dependencies or memory-mapped reaction storage. The experimental
`assess_feature_domain` name remains importable but raises `NotImplementedError`
unless the wheel was built with `--features research`. To retain its previous
behavior, run `maturin build --release --locked --features research` from `python/`
and install that local wheel. Use a separate output directory for each variant.

On December 15, 2026 the production and research wheels each passed 74 binding
tests on CPython 3.12.13. The final production wheel repeated those 74 tests.
Offline installation, local validation and removal succeeded on standard CPython
3.11.15, 3.12.13, 3.13.14 and 3.14.4 on Ubuntu 26.04.1 LTS x86-64.
See [platform evidence](https://github.com/AndrejRumenovski/StericX/blob/main/docs/pilot_qualification/PLATFORM_QUALIFICATION.md)
for exact build boundaries. The restricted evaluation archive remains uncleared
for external distribution.

Source coordinates use Å and zero-based indices. Native molecular descriptors
retain f32 kernels; statistics use f64. Density mode is a separate validated
node-quadrature calculation with explicit units, threshold and provenance.
Missing conformers and unavailable populations remain visible.
`molecular_features` handles explicit free-ligand and metal frames, optional
certified volumes and saved electronic results. Inspect each outcome, missing
property and `target_met` flag before aggregating.
See the [API contract](https://github.com/AndrejRumenovski/StericX/blob/main/docs/commercial_readiness/API_CONTRACT.md)
and [examples](https://github.com/AndrejRumenovski/StericX/blob/main/docs/pilot_qualification/INTEGRATION_GUIDE.md).

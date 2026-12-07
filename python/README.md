# StericX Python development package

A thin Python interface to the Rust steric-descriptor engine. This development
version is not a published PyPI release. Build a local wheel with
`maturin build --release --manifest-path python/Cargo.toml` from the repository,
or `python -m pip install ./python` for a source installation with Rust installed.

Production wheels include the descriptor engine without legacy reaction models,
CLI dependencies or memory-mapped reaction storage. The experimental
`assess_feature_domain` name remains importable but raises `NotImplementedError`
unless the wheel was built with `--features research`. To retain its previous
behavior, run `maturin build --release --locked --features research` from `python/`
and install that local wheel. Use a separate output directory for each variant.

An earlier candidate passed 71 package tests in all 12 Python 3.11–3.14 / Linux
x86-64, Windows x86-64 and macOS arm64 CI combinations, including optional adapters.
Those results identify that historical candidate, not every later source build.
The commercial-readiness campaign tests fresh production and research wheels on
the available Linux host. Platform support is limited to recorded runtime evidence.

Source coordinates use Å and zero-based indices. Native molecular descriptors
retain f32 kernels; statistics use f64. Density mode is a separate validated
node-quadrature calculation with explicit units, threshold and provenance.
Missing conformers and unavailable populations remain visible. See the repository
scientific methods and independent-validation reports for the admitted scope.

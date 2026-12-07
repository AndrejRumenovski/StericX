# Production parser fuzz harness

This separate, nonpublished crate uses libFuzzer/AddressSanitizer through
`cargo-fuzz`. It does not add a dependency to the production installation.
Targets XYZ, SDF/topology, XYZ ensembles, PySCF export JSON, xTB JSON/log handling,
xTB WBO and Cube density parsing. It supplies synthetic calculation provenance;
accepted bytes are not evidence of quantum convergence or chemically valid input.

From the repository root, after installing a compatible nightly and cargo-fuzz:

```sh
cargo +nightly fuzz run --fuzz-dir docs/commercial_readiness/fuzz \
  parsers .stericx/commercial_readiness/fuzz_corpus \
  -- -max_total_time=60 -seed=20261207 -max_len=4096 \
  -rss_limit_mb=1024 -timeout=2
```

Use a separate corpus directory for a new campaign. Keep its initial bytes,
compiler/tool versions, lock, harness hash, log and any crash artifacts. The
fixed seed does not guarantee identical exploration across different initial
corpora, sanitizer/compiler versions or elapsed-time limits.

The production-aligned lock has 22 shared registry identities equal to the root
lock, plus fuzz-only dependencies. Do not refresh every transitive package merely
to update this harness. A lock copied from the root can be resolved with Cargo
without globally upgrading it; compare `(name, version, source, checksum)` for
shared packages. Cargo may elide version suffixes in dependency references when
only one version remains, so compare resolved identities rather than raw strings.

Two finite runs found no crash. Their evolving starting mutation corpora were
not separately frozen; exact execution-count reproducibility is not claimed.
The initial fresh-resolution diagnostic lock is preserved under
`../results/security/fuzz_initial.Cargo.lock`. The final local corpus and all
logs remain under `.stericx/commercial_readiness/`; no corpus is shipped as
customer data. See `../SECURITY_AUDIT.md` for scope and remaining limitations.

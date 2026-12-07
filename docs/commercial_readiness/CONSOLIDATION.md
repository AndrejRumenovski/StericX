# Consolidation measurements and verification

Baseline for this change: `6dd72f6f` (the frozen incoming source plus the isolated
parser hardening). The source itself and the production baseline remain in Git;
the pre-change CLI and a separately restored source tree are also retained locally.
No scientific kernel or constant was changed by the feature separation.

## Measured effects

All dependency counts below exclude local packages and count unique native Linux
x86-64 normal/build packages, not target-independent lockfile entries. Versions
and full commands are in [consolidation_dependencies.json](results/consolidation_dependencies.json).

| Measure | Before | Production selection | Interpretation |
|---|---:|---:|---|
| Rust library native dependency packages | 39 | 21 | CLI and reaction storage/model dependencies excluded |
| CLI native dependency packages | 39 | 34 | Descriptive CLI retains clap; research storage excluded |
| Python native dependency packages | 46 | 31 | Python no longer compiles CLI or research; research wheel has 34 |
| CLI release executable bytes | 3,447,536 | 1,830,384 | 46.9% smaller, same compiler/release profile |
| Library source modules read by compiler | 44 | 31 | Depfile evidence; excludes Python binding source |
| Physical lines in those library modules | 16,816 | 10,568 | Includes comments, embedded tests and cfg blocks; not cyclomatic complexity |
| Source bytes in those library modules | 620,924 | 388,324 | Repository evidence remains, only production compilation is narrower |
| Initial diagnostic wheel bytes | 972,023 | 959,001 | Includes metadata/SBOM differences; see packaging issue below |
| RSS median, 1 thread, synthetic batch | 6,544 KiB | 5,668 KiB | Five native processes each, ordinary-host diagnostic |
| RSS median, 6 threads, synthetic batch | 7,872 KiB | 6,964 KiB | Not a universal memory guarantee |

The 20 alternating CLI runs use two distinct synthetic four-atom geometries,
1,000 repeated valid calculations plus one malformed record, identical options,
one/six threads and warmed file caches. Every stdout and stderr byte matches.
No sample was removed. Wall medians are 64.458/64.313 ms (before/production,
one thread) and 16.086/16.111 ms (six threads). No quiet host admission was
attempted: these timings establish no new controlled speedup. Numerical
algorithms are unchanged. [Raw trial summaries, ranges, MAD and source scope](results/consolidation_diagnostic.json).

Recorded CLI release build times were 31.325 s before and 17.163 s production;
wheel builds were 37.105 s baseline, 29.321 s production and 30.017 s research.
Their caches and concurrent host activity differ, so the times are **not a matched
build-speed comparison**. Build receipts preserve CPU/RSS and commands. The
baseline wheel actually used the separately restored `6dd72f6f` source;
[its explicit source manifest](results/pre_consolidation_source.json) is the
authority for that build, because the original wrapper's source manifest covered
the surrounding working checkout. No dependency version was changed by hand;
the Python lockfile drops unreachable CLI packages during offline resolution.

The [artifact manifest](results/consolidation_artifacts.json) preserves hashes,
wheel contents and sizes. These are initial **local diagnostic wheels**, not
approved evaluation/distribution packages. Inspection found Python `__pycache__`
entries in working-tree-built wheels and no bundled license texts. Packaging
must exclude caches and carry verified license/notice files before evaluation
package completion. The baseline archive lacks those working-tree caches, so
the small wheel-size difference is not solely the result of feature separation.

No line/branch coverage tool was run for this change; test counts below are not
coverage percentages. No dead scientific method was removed on the basis of
line count or timing alone. The [480-record API ledger](results/feature_declarations.json)
classifies 231 A, 51 B, 32 C and 166 D declarations/support types/re-exports. It is
a lexical inventory, not a count of 480 independent descriptors. Research paths
are absent in the selected production graph; default Rust callers retain them.

## Validation

| Check | Result / receipt |
|---|---|
| Library only, no default features, all targets | 140 passed; `production_library_rust_v2.json` |
| Production CLI, all applicable targets | 172 passed; `production_rust_v2.json` |
| Legacy compatibility, all targets/features | 407 passed; `compatibility_rust.json` |
| Production and all-feature strict Clippy | Passed; `production_clippy.json`, `consolidation_clippy_all.json` |
| Fresh offline production wheel installation | 74 passed, no skips; `production_wheel_install_tests.json` |
| Fresh offline research wheel installation | 74 passed, no skips; `research_wheel_install_tests.json` |
| Before optional Python packages are installed | Both variants import and calculate a synthetic descriptor; validates optional dependencies are actually optional |
| Python domain behavior | Production checks `NotImplementedError`; research runs original independent NumPy covariance/distance test |
| Production boundary help/commands | Existing clap small-stack test retained; research commands explicitly rejected in production |
| Format/lint support scripts | Passed after formatting the baseline freezer with identical Python AST; frozen receipts not rewritten |

Initial configuration attempts failed because the CLI contract test still
expected research commands, a CLI example lacked its target prerequisite, and
the wheel check wrapper received options after its remainder argument. Those
receipts remain. Fixes were explicit target/contract separation and corrected
invocation, not weakened scientific fixtures. A measurement controller and its
outer wrapper also selected the same receipt name; measurements completed, the
wrapper refused overwrite, and [the failure record](results/consolidation_diagnostic_wrapper_failure.json)
preserves the raw-log hashes. The wrapper now saves local start/final receipts
before exporting its summary so a collision cannot lose provenance.

CI configuration now exercises production library/CLI selections alongside the
complete legacy suite. These are local validation results; the changed CI has
not been pushed or remotely executed. Subsequent fresh replay preserves all
128,021 historical outputs across thirteen lanes with zero differences
([receipt](results/historical_exact.json)); the production CLI also passes all
172 tests on actual Rust 1.85 (`consolidation_msrv.json`). The first minimal-source
replay build required explicit Cargo target paths; its failed receipt is retained.
Final platform, security, ownership/licensing and evaluation-package checks remain
campaign work. Initial wheel-content issues were corrected and verified in the
separate [packaging change](PACKAGING.md).

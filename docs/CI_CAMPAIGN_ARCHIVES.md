# CI integration after the coordination campaign

The scientific campaign closed at `2b568c63`. The subsequent GitHub-push preflight
found that its two newest campaign directories had not yet been registered with
the repository's existing immutable-archive CI gate. Their executed source files
remain byte-for-byte unchanged. Exact filename exclusions in each `.ruff.toml`
are permitted only when they match the pinned seal's Python files; CI verifies
hashes and syntax and rejects broad exclusions, changed files, missing index
entries and new nested helpers hidden by an archived name. New helpers continue
to inherit the root Ruff rules.

The existing verifier now also reads the predictive campaign's hash-only `files`
map and the coordination campaign's `files` metadata map. SHA-256 verification
remains mandatory; recorded byte counts are additionally verified where present.
The pinned seals are unchanged. The inherited tamper tests and new manifest
variants total 59 passing tests. This check covers published campaign paths;
it does not claim to validate absent workstation files or freeze active production
files forever merely because an old campaign recorded their hashes.

Two active Python files were formatted to pass the normal repository checks:

| File | Change |
|---|---|
| `python/stericx/__init__.py` | Formatting only; before/after Python ASTs are exactly equal |
| `python/tests/test_coordination_electronics.py` | Formatting, import ordering and local variable `l` renamed `lumo`; equations and assertions are unchanged after normalizing those two permitted differences |

The clean-checkout Rust documentation build also detected an angle array being
interpreted as a broken documentation link. The array in `src/coordination.rs`
is now rendered as inline code. This is a documentation-only correction.

No Rust calculations, constants, inputs, numerical defaults, benchmark trials,
raw evidence or previous source seal changed. The original source seal remains a
record of the campaign commit; the formatting/documentation changes below intentionally
have new hashes and are separately represented in Git history.

| File | Before SHA-256 | After SHA-256 |
|---|---|---|
| `python/stericx/__init__.py` | `c772871362ce5b103523c5035f9f107428beb7325ca641e4de9beeaa0209e43c` | `f6f6cb779f8edf684dfc8e42bec60662c86f7a1d262b55364f9fe1bced0ee11c` |
| `python/tests/test_coordination_electronics.py` | `959669a345352d0c9e7b1f51ab3982fdb63f8b73ea203eb6d0e9b0b0eeec1b5b` | `819447f69f995ea1b42d2b669e0a9967cb70d50f9b8bfc13577f058afdb09411` |
| `src/coordination.rs` | `fa0a991523c58b3a459672fa39caf35f83932f360b82d49267506e5c65ace0fb` | `7d9620c3dc1405f78858c339c33fa001c41c218e809c4141c2bb38c936f02cb4` |

The historical data's original CRLF/trailing spaces in source XYZ, CSV, external
quantum output and generated SVG files are preserved. They are evidence bytes,
not reformatted source code. The pre-existing untracked `docs/media/` directory
is unrelated to this push and remains untouched. No CI workflow, assertion or
scientific acceptance threshold was removed to obtain passing checks.


## Rust 1.100.1 follow-up

The first hosted quality job used Rust 1.100.1, newer than the local Rust 1.97
preflight, and rejected index-only tensor loops under `needless_range_loop`.
The polarizability anisotropy traversal now enumerates the same three rows and
three elements in exactly the same order. Each subtraction, square and addition
is unchanged. This does not change the tensor formula or suppress the lint.
The original failed CI run remains visible; a corrective commit receives its own
full CI run. The exact hosted toolchain and archived integrated-feature replay
are used for validation before the corrective push.

The exact Rust 1.100.1 preflight passes formatting, strict Clippy, Rustdoc and all
403 all-feature tests. All 85 archived integrated-feature requests replay exactly,
including the deliberately rejected response; only existing `_seconds` fields
are excluded. [Validation receipt](ci/coordination_rust_1_100_1.json). The historical
benchmark measurements remain bound to their original binaries; this spelling
change is not a new performance claim.

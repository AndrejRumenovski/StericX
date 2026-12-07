# CI portability and source-archive follow-up

The first push of sealed commit `9f77fdc8` exposed two CI failures. The original
campaign receipts and package remain historical evidence and are not rewritten.

- [macOS Rust job](https://github.com/AndrejRumenovski/StericX/actions/runs/47943250509/job/147061958653):
  the special-file discovery test exceeded the Unix socket pathname limit under
  the runner's long temporary directory. The test now uses a symlink to the
  nonregular `/dev/null` device. It retains the same rejection assertion and
  exercises the same file-type guard; no production discovery code is changed.
- [Source-distribution job](https://github.com/AndrejRumenovski/StericX/actions/runs/47943250199/job/147061958039):
  Maturin attempted to add both root and Python license copies to the same archive
  path. Python's copies now reside under `python/licenses/`, and metadata plus
  notice-generation/wheel-validation helpers use those paths. The license and
  attribution bytes are unchanged. No license terms or scientific code change.

Both failures were reproduced locally before correction. A deliberately long
`TMPDIR` reproduces the socket failure and passes with the device fixture. Maturin
1.16.0 reproduces the duplicate-license error and then builds the corrected source
archive. A wheel built from the extracted archive installs offline into a fresh
environment and passes all 74 binding tests. All three bundled license/notice
files match their source bytes. Full Rust regression passes 418 tests, strict
all-feature Clippy passes, and Rust/Python format/lint checks pass for the tracked
repository. Unrelated untracked `docs/media/` files remain untouched.

Local before/after logs and build artifacts are retained under
`.stericx/ci_repair_20261207/`. Existing GitHub CI continues to run both platform
tests and source-archive installation; neither failing check was disabled or
relaxed. Technical source-archive validation does not clear the separate ownership
and research-dataset redistribution questions in LICENSE_AUDIT.

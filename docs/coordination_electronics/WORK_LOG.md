# Campaign work log

2026-11-30: Baseline commit `16066f69999bbafdf56ec53f7de2f134b4bdfb4b` frozen
in `1482aeb3`: 494 source/evidence files, 7,464 molecular/data files, and 128,021
historical response rows. Protocol committed in `2be7e390` before new tables/fits.
User's untracked `docs/media/` is untouched.

New research has recovered the Lu2022 original supplementary archive from Europe
PMC after publisher/PMC download failures. All HTTP responses and hashes remain
under `.stericx/coordination_electronics/sources/`. Its graph-mapped panel comprises
51 published free/PdL/PdL2 structures and 410 rates, with original workbook
formulas checked against independently recomputed logarithms. The initial
`lu_ingestion_v1` failed because RDKit rejected a valid scientific-notation XYZ
token; v2 builds its connectivity container directly from parsed binary64 points.
No original coordinates were changed. P(sBu)3 has mismatched unspecified
stereoisomers (bis-ligated RRR versus mixed configurations in other forms) and
must be excluded from primary matched representations. Absolute experimental
stereochemistry is not proved for the other ligands.

The first tiny-ball finite-grid test missed a 0.15 Å³ accuracy request at the
default 0.01 Å³ density. The certified bound passed. The finite-grid test was
repeated at explicit 0.0001 Å³ density with the same 0.15 Å³ request and passed;
no production constant/tolerance was altered. This is a test-resolution failure,
not a corrected kernel defect. Five new coordination tests pass.

Actual xTB 6.4.0 water JSON/WBO/stdout/stderr and PySCF 2.15.1 water/OH outputs
are preserved. PySCF water includes six finite-field response SCFs and explicit
six-point Coulomb ESP values. OH tests alpha/beta occupations. Six initial
electronic tests pass. A first strict Clippy run rejected an eight-argument parser;
the parser now accepts an explicit artifact bundle. No quantum result is inferred
from orbital energies, and spin-unresolved/fractional occupations remain explicit.

All new calculations use the isolated `/tmp/stericx-coordination-qc` environment.
Its exact dependencies and controller hashes will be frozen in final evidence.
The former campaign's temporary PySCF environment no longer existed; its old
outputs and receipts remain historical evidence.


Coordination APIs committed in `e1edf351`; electronic extraction in `d780bf2d`;
integrated features, ensembles and training-only domain diagnostics in `9df4d1af`.
No established numerical kernel or production default was changed.
Three COD Ni(dppe)Cl2 deposits were symmetry-expanded and their complete dppe
connectivity and deposited Ni-P/Ni-Cl distances independently checked. Crystal
preparation v1 failed on Gemmi row slicing; v2 failed on relative-path receipt
construction; v3 succeeds. Partial artifacts are retained, not admitted.

All 51 new GFN2 single points and nine fixed-subset tight optimizations converged.
All 60 coordinate audits preserve inferred ligand connectivity and mapped stereo;
all explicit Pd-P distances pass the broad 1.8-2.9 A rejection screen. This does
not prove a ground state, minimum, or catalytic identity. Feature extraction v1
caught two CRLF byte changes introduced by universal-newline reading; preserving
raw text bytes fixed both. v3 also corrects the provenance category of newly
optimized coordinates, without changing their numerical descriptors. There are
80 successful feature requests including separate all-ligand occupancy lanes.

The matched predictive panel freezes 390 measurements for 16 identities before
fitting. All prespecified ridge/OLS/elastic-net/PLS/Huber/GPR family evaluations
completed, with ligand, branching, substrate and published-transfer sensitivities.
No parameters were changed after observing results. Only three broad subclasses
are available. More features do not consistently help; domain abstention does
not consistently lower error. Native AD flags both historical 102.845671 kcal/mol
and -111.239312 percentage-point predictions, preserving the values. Fractional
logit evaluates bounded means without outcome clipping or endpoint pseudocounts.

The integrated ensemble analytical test initially asserted bit-exact sqrt(1);
the reduction yielded 0.9999999999999999. The test now uses a 2e-15 equation-check
tolerance; production arithmetic was not altered. All new targeted tests and
strict Clippy pass. Full Rust all-targets and 74 Python tests pass. The first
historical replay build used an obsolete observer missing certified-API aliases;
its failure is retained. A second build uses the already validated prior adapter.
Hardware counters are inaccessible (perf_event_paranoid=4); no cycles/IPC claims.


Historical replay now preserves all **128,021** parsed JSON outputs exactly.
The first independent-reference replay used the new QC environment and stopped
on the pinned-reference environment gate; the corrected run uses the existing
`.venv` with exact original package versions. The new Rust suite also passes
under Rust 1.85.0. The no-allocation WBO token parser saves 30/free or 110/metal
allocations per sample call, with all 80 integrated outputs exactly unchanged
apart from runtime fields. Corrected Valgrind runs pass Memcheck with zero errors;
the failed first run could not load LD_PRELOAD interceptors through a path with
spaces and is not valid memory-safety evidence. No suppression was introduced.

The explicitly exploratory generated PdL ensemble lane started after the primary
single-state results. It samples three fixed-seed ETKDG starting structures per
eligible ligand, without reading responses. All 48 optimizations converged;
two failed ligand-connectivity screens. A further six states have ambiguous
short Pd-C contacts and are excluded from the P-only coordination panel before
ensemble fitting. The remaining 40 states cover 15 ligands/370 matched responses.
No states merge under the fixed RMSD+energy duplicate rule. Mean and approximate
energy-weighted models are retained even when worse. No outcome-guided filtering.

Ni(dppe)Cl2 GFN2 optimization converges with preserved organic connectivity, but
shortens Ni-Cl markedly relative to the crystal. Isolated-dppe relaxation also
converges but its 2.742 A P-P contact triggers an inferred-connectivity change;
it is retained as an unresolved distance-heuristic conflict, not claimed ligand
destruction. The initial crystal P-P separation is 2.943 A. No certificate of a
vibrational minimum has been produced for these geometries.

Final-source replay again preserves all 128,021 historical records exactly. Stable
and Rust 1.85 suites each pass 399 tests; the rebuilt extension and independently
installed local wheel each pass 74 Python tests. Apple ARM and Windows compile
checks pass; no fresh runtime/Miri claim is made. The campaign-created untracked
source-tree extension was archived and removed after the local wheel install.
The original `docs/media/` remains untouched.

The original 2008 rate table has one disagreement with the later workbook
(m-fluoro/P(tBu)3, 3.853 versus 3.833). The frozen 390-row analysis is preserved,
with separate 389-row conflict-excluded and 319-row original-verified results.
No source value was silently corrected. Source2 supplementary retrieval remains
unsuccessful, including additional publisher routes returning 403/404. All failed
responses retain their receipt and content type.

A fresh complete statistical rerun reproduces 46,800 raw predictions in eleven
files exactly. A separately locked nine-Murcko-scaffold sensitivity adds 5,070
predictions with no outer ligand overlap and unchanged inner tuning. It is
secondary, not a replacement for the primary experiment. The frozen family key
`acyclic` means neither Cy nor Ad and includes benzyl substituents; prose now
clarifies that operational name without changing assignments or outcomes.

The free P(iPr)3 DFT geometry converges; its initial polarizability tensor fails
the unchanged symmetry check. A single tighter SCF/grid response calculation
passes without symmetrization. Two independent reference attempts used an
exact-symmetry shortcut; the general trace/Frobenius identity resolves their
formula mismatch without altering Rust or tolerances. All failures are retained.

The Pd optimization reaches its original 1,800 s limit without convergence.
Its actual temporary geomeTRIC trajectory and final frame are preserved and
structurally audited, but not admitted as optimized. A distinct single point on
the original published PdL coordinates converges in 70.14 s. Ni singlet PBE
converges in 919.79 s; a separate CIAH pilot fails to converge within its 600 s
budget and is not retained as a solver replacement. This is not a universal
solver ranking. Three remaining Ni jobs are administratively rescheduled at
unchanged settings to run concurrently on six threads. Queue interruptions are
preserved separately from chemical/SCF failures.

Performance controls pass all 56 functional preflight executions and preserve
the legacy workload fingerprints. The host was busy, so this is not quiet
timing evidence. Original/final CLI binaries and an identical current parser
harness with only the old WBO parser are sealed. The first shared Cargo-target
parser-control build failed; the isolated-target retry succeeds. Deterministic
allocation savings remain the accepted optimization evidence. Controlled timing
must follow completion of the outstanding calculations and the requested quiet
window confirmation.

Both stable and Rust 1.85 all-feature configurations pass 403 tests, in addition
to the 399 default-feature checks. The locally wheel-installed binding passes
all 74 Python tests. Every Python example in API_USAGE.md was executed. The
portable evidence design now includes original retrieved sources and all
benchmark trial/resource JSON records, while large repeated stdout tables remain
in the separately checksummed local diagnostic archive.

Final Ni batch: TPSSh singlet converged in 1,335.65 s; PBE/TPSSh triplets
reached 1,800.30 s timeouts without exports. No vertical spin gap is reported.
The final integration audit accepts four of five new DFT exports; the original
free-phosphine tensor remains rejected. Independent electronic checks accept
six of seven exports including water/OH fixtures. All owned QC jobs finished.
The user-requested quiet-window question was issued only after calculations,
regression/model tests and final scientific integration finished.

Ordinary-load timing completed 504 executions with exact legacy fingerprints.
Both quiet endpoints failed (0.3476/0.3186 busy-core equivalents); no controlled
speed claim is made and the quiet-window question remains pending. Six-thread
legacy throughput is 32,908.6 files/s with a before/after interval crossing 1.0.
Parser/combined timing intervals also cross 1.0; allocation savings remain exact.
All trials, including noisy legacy runs and shifts in untouched modes, are kept.

Archive verification succeeded: 3,153 portable science files and 5,517 local
diagnostic files. Portable Rust replay reproduced all 85 requests exactly,
including the failed original tensor response; only runtime keys were excluded.
The final report explicitly marks controlled timing pending: no quiet-window
answer has arrived, and no confirmation is inferred from elapsed time. All
scientific computation and engineering validation are otherwise complete.

Completion audit found a feasible missing comparative performance control.
Rebuilt the admitted three-radius wrapper against current Rust. Rejected a first
build with dependency upgrades and a first preflight with a stale historical
controller hash. Recovered the exact controller from 69faf820 and retained all
other gate bindings; a lock-preserving build changes no production dependencies.
Twelve preflight and 108 diagnostic executions reproduce all per-tool admitted
outputs. Both quiet endpoints fail; no controlled/default-workflow claim follows.
The full requirement audit keeps phase 19 pending and preserves all other limits.


2026-12-07 — Explicit quiet-window authorization and campaign closure.
The user authorized proceeding, closing unnecessary processes if needed and
pausing Warp. Used reversible individual SIGSTOP/SIGCONT with a detached
900-second watchdog for the Warp GUI and two Discord GUI processes. Kept the
terminal command runner, shells, agent and system services running. No kills.
Initial readiness failed on 0.1828 I/O-wait cores; preserved it and waited for
activity to settle. The original host thresholds remained unchanged.

The 504-execution native suite and 108-execution external suite both completed,
with all four pre/post gates passing and every scientific output check passing.
No trials were removed. Native six-thread legacy throughput was 34,106.1 files/s;
original/final paired time ratio 1.0080 [0.9803,1.0283]. No clear parser latency
improvement: the allocation savings remain the justified optimization. Warmed
Morfeus/Rust ratios were 101.77×/110.67× for one/six workers; corresponding
common-point DBSTEP-kernel workflow ratios were 95.30×/99.99×. These are the
specified twelve-conformer, three-radius workflows, not default-API or DFT ratios.

Released the guard after the external postflight. All three exact identities
resumed at 19:54:31 UTC and were independently verified running at 19:54:36 UTC.
Guard implementation committed separately as 58aac1e1. Recorded environment,
affinities, governors, plan, source snapshot, failed readiness and restoration.

The closing audit checked all 168 production/test/example files plus two root
Cargo files against the preceding seal, all earlier evidence receipts and three
archives, every benchmark binding and raw stream/resource hash. An initial audit
assertion incorrectly expected 168 including the two Cargo files; corrected the
count to 170, preserving the rejected controller and error. No data or acceptance
criterion changed. New immutable timing bundles contain 1,469 compact and 2,473
full local diagnostic files, with complete reread/hash verification. The earlier
ordinary-load timing and scientific failures remain intact.

Final reports now close phase 19 and all feasible success criteria. General
predictive superiority, complete conformer/spin searches, minima/solution free
energies and genuinely untouched external transfer remain unestablished. The
final source seal follows all report edits; final documentation/evidence commits
are discoverable in Git history without recursive embedded commit IDs.

Fresh final preservation re-hashed 494 original protected files, 7,464 molecular
inputs and all thirteen historical lanes containing 128,021 rows. Inputs/history
remain unchanged; only the five already documented additive source/binding edits
differ from the original baseline. The complete new receipt equals the prior
preservation receipt exactly. Report links and Git whitespace checks pass.

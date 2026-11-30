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

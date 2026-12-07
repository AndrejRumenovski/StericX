# StericX commercial-readiness assessment

Assessment date: 2026-12-07. **Classification: commercial evaluation candidate
within the defined local scientific scope. External distribution is blocked.**
This campaign is a completed local engineering/scientific assessment, not a
commercial launch, legal clearance, customer pilot, regulatory qualification or
independent third-party certification. Existing licenses remain unchanged.

## 1. Executive summary

StericX is a native molecular descriptor and featurization engine for computational
chemistry pipelines. Its strongest supported purpose is repeated geometric
featurization, explicit metal-centered analysis, conformer summaries and extraction
of supported saved electronic results. It complements upstream structure generation
and quantum solvers. It does not claim general reaction prediction.

The campaign recovered the December 7 source/evidence baseline, narrowed production
builds while preserving compatibility, fixed input/allocation/filesystem hazards,
patched known dependency findings, expanded independent numerical assurance,
reproduced the original electronic model and all locked ablations, measured large
synthetic workloads, improved bounded output writing, and prepared a locally
verifiable evaluation workflow and package. All 128,021 specified historical
scientific outputs remain exact after the dependency updates.

The decisive remaining blockers are ownership/data-redistribution clearance,
actual customer/workflow validation, current non-Linux runtime qualification and
some restricted scientific conventions/precision budgets. These prevent a claim
of pilot-ready or production-ready commercial software. They do not invalidate
the documented Linux scientific evaluation scope.

## 2. Feature consolidation

The [feature audit](FEATURE_AUDIT.md) inventories 480 lexical public declarations,
support types and re-exports: 231 essential, 51 specialized, 32 optional and 166
experimental/research. These are not 480 independent descriptors. Each entry has
a purpose/classification; family-level records document definitions, users,
validation, cost, dependency/API exposure, alternatives and limitations.

Retained production families include Sterimol, finite-grid and certified continuous
occupied volume, regions and radius profiles, transformations, explicit metal
geometry/donor mapping/distances/angles/bite angles, atom selection, conformer
statistics, validated electronic extraction, integrated featurization, batches
and Rust/Python/CLI interfaces. Density-grid volume and restricted physical/algebraic
helpers retain their distinct definitions and limited claims.

Legacy reaction regression, dataset-dependent models, domain heuristics and packed
research storage are isolated behind `research`. The normal Python wheel excludes
them; Rust defaults retain existing callers and production integrations opt out
explicitly. Research datasets/controllers, failed experiments and negative results
remain in their historical locations. No established descriptor was removed
merely because a predictive experiment failed. No public API was silently deleted.
No new solver, pathway search, transition-state optimizer or microkinetic platform
was added. No further feature was classified redundant without evidence.

[Measured consolidation](CONSOLIDATION.md) reduced native Linux dependency counts
from 39 to 21 for the selected library, 39 to 34 for the CLI, and 46 to 31 for the
Python native graph. The matched consolidation CLI shrank from 3,447,536 to
1,830,384 bytes. Compiler-read modules changed from 44 to 31 and physical source
lines from 16,816 to 10,568. These are compilation/source measures, not scientific
coverage or a goal of minimizing lines. Required notices increase package size.
Build-time samples have different caches and do not establish a build-speed ratio.

## 3. Scientific defensibility

[SCIENTIFIC_SPECIFICATION.md](SCIENTIFIC_SPECIFICATION.md) specifies every supported
family's mathematical meaning, units, inputs, centers/frames, radii, atom policies,
algorithms, precision, errors, ranges and limitations. It distinguishes sampled
finite grids, continuous estimates, certified enclosures, exact identities,
method-dependent electronic results, statistical summaries and justified physical
populations. A geometric enclosure is not chemical or radius-model certification.

[REFERENCE_DISCREPANCIES.md](REFERENCE_DISCREPANCIES.md) registers nineteen families
of disagreements, including topology, B1 sampling, directional L, explicit versus
virtual centers, 2.1/2.28 Å defaults, radii/hydrogens, atom mapping, frames/regions,
and electronic provenance/response conventions. No kernel was changed merely to
match another implementation. Unresolved or convention-specific cases restrict
claims; historical negative comparisons remain visible.

New [independent numerical assurance](NUMERICAL_ASSURANCE.md) uses rational sphere-cap
integrals and a Machin-series π enclosure, 256 cases across three methods (768
enclosures), extreme scales, seeded rigid-motion/order/duplicate tests and regional
symmetry. The fixture regenerates identically. Fresh regional/profile validation
covers 1,248 and 936 analytical integrals with no invalid enclosure. All eighteen
original geometric stress targets meet their unchanged requests. Four stringent
regional targets remain unmet even at 1,048,576 cells, with justified bounds and
false status retained. Success at separate looser targets does not erase them.

Electronic validation freshly reproduces 85 portable feature rows, audits seven
canonical exports (six accepted and one deliberate rejection), and passes 4,126
independent reference comparisons. Supported inputs are the documented xTB 6.4.0
path and canonical PySCF export; unsupported raw output formats are not advertised.
Extraction validates identity, atom order, convergence and method provenance;
missing responses remain absent. Independent batches may contain different methods,
but scientific comparability is not automatic and ensemble aggregation checks
compatibility. StericX does not originate the external quantum calculation.

The [locked electronic ablation](EXPERIMENTAL_EVIDENCE.md) exactly reproduces 1,170
original control predictions. The full panel is HOMO, LUMO and donor GFN2 charge
**plus the substrate oxidative-addition covariate**, on 390 observations/16 ligands/
three subclasses. RMSE 0.711681 and R² 0.852615 reproduce. HOMO dominates; a two-feature
panel reaches 0.704156 within the same restricted experiment. Removing the substrate
covariate raises full-panel RMSE to 1.543668, and influential ligand deletions raise
it to about 1.4. All subsets, capacity controls and deletions are retained, without
promoting a general predictor. Earlier failed ensemble/rate hypotheses persist.
A new public 50,688-record ORD candidate was verified at file/identity level; chemical
mapping, independent prediction validation and redistribution clearance are not
established. It is excluded from the evaluation package.

## 4. Performance and memory

Historical controlled results remain **34,106.1 files/s** on the six-thread legacy
workload, **110.67×** matched Morfeus workflow ratio, **99.99×** matched DBSTEP
occupancy-kernel ratio and the two specified electronic extraction rates. These
refer to their original source/configurations, not every descriptor or platform.

[New industrial measurements](INDUSTRIAL_BENCHMARKS.md) cover 100, 1,000, 10,000 and
100,000 mixed synthetic JSONL calculations, native stages/allocations, explicit
metal geometry, saved electronic output, certified requests, radius profiles,
1,000 synthetic conformations and one million repeated native calculations.
Distinct structures and repetition are explicitly counted. No customer dataset
or million-unique-molecule workload is claimed.

On the Ryzen 5600G host, one million repetitions of one four-atom geometry take
median 19.3821/10.4818/5.7000 s at one/two/six threads. The final full Python JSONL
workflow takes median **24.9248 s for 100,000 calculations**, about **4,012/s**, with
**33.21 MiB** median process peak RSS. Late RSS samples plateau in the observed
workload; this is not a universal heap bound. All repeated and thread-varied
outputs match exactly. Receipt-level ranges, MAD, CPU time, RSS and settings remain.

Separate modeled-instruction flamegraphs and Python profiling identify real costs:
occupancy for large geometries, regional refinement for certification, allocation/
map work for aggregation, and substantial Python JSON/output overhead. Hardware
counters were unavailable; no cycles, IPC or bandwidth were fabricated. A fixed
1 MiB output buffer, still flushed per bounded chunk, reduces traced writes from
10,003 to 82; four alternating pairs reduce median elapsed time from 2.9831 to
2.2440 s with identical bytes. It is retained after adversarial/interrupt checks
and reprofile. No new unsafe code or scientific approximation was introduced.

The matched native/Morfeus/DBSTEP preflight passes 56 geometries at five worker
counts, 840 ordered tool-specific result rows. A fresh controlled timing attempt
stops before sampling because the unchanged busy-host threshold fails. The new
measurements are therefore diagnostic; no new controlled competitor ratio is
claimed. Unrelated processes were not paused. Rejected historical optimization
experiments remain preserved.

## 5. Engineering quality

Accepted hardening bounds untrusted XYZ/SDF count handling, prevents shared
predictable temporary-file collisions/symlink replacement, and consolidates
directory walking with active-ancestor cycle and special-file detection. Minimal
before/after failures and regression tests are preserved. Filesystem walking is
not a hostile-filesystem sandbox and atomic replacement is not fsync durability.

The [API contract](API_CONTRACT.md) describes stable schemas, defaults, units,
per-record outcomes, tolerance/missing-property status, compatibility and GIL/
thread behavior. Existing string-bearing errors remain; a uniform typed taxonomy
and zero-copy NumPy coordinate input are not falsely advertised. Production Python
uses the Rust algorithms. The bounded evaluator retains positional errors, duplicate
identities and partial scientific results; interruption preserves an observed
valid prefix but no automatic resume is promised.

Final all-feature/all-target Rust regression passes **418 tests**. Production and
research patched wheels each pass **74 Python tests**. Rust 1.85 production checks,
strict Clippy, analytical/property tests, malformed-input regressions and exact
historical replay pass in their recorded scope. Test counts are not line/branch
coverage percentages. The [security audit](SECURITY_AUDIT.md) records targeted
ASan fuzzing, four Miri tests, Memcheck, static review, dependency audits and CLI
network tracing. It does not claim exhaustive memory safety or vulnerability freedom.

The clean-checkout build uses committed source, new target directories and offline
cached dependencies. Its 26 commands succeed: Rust 1.85 CLI/library/consumer,
clean wheel build, isolated wheel installation and six examples/eight adversarial
workflows on CPython 3.11.15, 3.12.13, 3.13.14 and 3.14.4. The first restore failed
one historical data-dependent test; restoring its 56 local-only fixtures makes all
64 library tests pass, without skipping or weakening it. The rebuilt wheel is
also subjected to the full binding suite. This is same-host independent-source
reproduction, not a separate organization's validation.

[PLATFORM_SUPPORT.md](PLATFORM_SUPPORT.md) distinguishes Linux runtime evidence
from current Windows x86-64/macOS ARM64 type-checks. A Unix-only test-module guard
removes a Windows warning; production behavior is unchanged. No current macOS
x86-64, Windows runtime or non-Linux wheel support is promised. Earlier platform
CI/QEMU records retain their historical artifact scope.

## 6. Licensing and distribution

[LICENSE_AUDIT.md](LICENSE_AUDIT.md) preserves MIT OR Apache-2.0 project terms,
historical license introduction, contributor aliases, 51 native dependency license
records, optional Python obligations, notices and dataset/asset classifications.
Git author history is not proof of sole ownership or assignment. Existing grants
cannot be retroactively revoked. Future proprietary/dual licensing or paid support
requires ownership and qualified legal review; no terms were changed.

Known serde_json and PyO3 advisories were patched; the new optional research
environment also resolves its recorded dependency findings. Full before/after
evidence and advisory snapshots remain. Original environments/evidence are kept
for sealed reproduction, with their known limitations documented.

The local evaluation package contains only an explicit allowlist: compatible Linux
CLI/wheel, original synthetic examples, a saved original PH3 parser demonstration,
runner/verification scripts, selected documentation, manifests and notices/SBOM.
No research molecular archives, unclear-license benchmark datasets, external solver
or heavyweight Python environment is bundled. A separate verification checkout can
contain historical test data; it is not the distribution candidate. Generic crate/
source packaging remains uncleared because its test/asset policy needs review.

The bundle is created, extracted, hash-checked and exercised locally by
`build_evaluation_package.py`; its receipt records exact contents, source commits,
commands, hash and size. **Nothing is published or externally distributed.** Package
technical success does not remove ownership, patent, attribution or data-rights
questions. Offline enterprise packaging should remain simple; no account system,
cloud service, license server, container infrastructure or purchase was introduced.

## 7. Customer value

[CUSTOMER_USE_CASES.md](CUSTOMER_USE_CASES.md) ties candidate workflows to public
Kraken, AQME, CSD-based catalysis, Morfeus and RDKit evidence. The most plausible
evaluators are ligand-screening, process/catalysis, conformer-analysis and molecular
data-engineering teams with existing structures and private pipelines. These are
workflow-fit hypotheses, not verified buyers. Alternatives can be broader or cheaper
to retain when descriptor computation is not a meaningful bottleneck.

[VALUE_MODEL.md](VALUE_MODEL.md) and its executable sixteen-scenario model use
explicit baseline fractions, allocated cores, hypothetical costs and integration
effort. A 110.67× subtask ratio yields only about 1.010× whole-workflow acceleration
when that stage is 1% of elapsed time, versus 9.25× at 90%. Compute savings can
be too small to repay integration. No actual customer savings, ROI, prices or
purchasing interest are invented. No company was contacted.

## 8. Supported claims

[CLAIMS_REGISTER.md](CLAIMS_REGISTER.md) gives exact wording, evidence, configuration,
assumptions, scope, reproduction/source identity and approval status for twenty-one
claim families. Supported claims concern the defined native engine, specified
numerical enclosures, exact historical preservation, validated supported extraction,
local operation and workload-specific measurements. Unsupported/prohibited claims
include universal superiority, arbitrary reaction prediction, quantum solving,
vulnerability freedom, regulatory approval, guaranteed savings and cleared
proprietary/dataset rights. Internal support is not external publication approval.

## 9. Readiness decision

**Commercial evaluation candidate** is justified for local Linux evaluation of the
documented descriptor/extraction scope. It has substantive scientific regression,
bounded-error behavior, patched dependencies, measured performance, tested integration
and a reproducible private-data workflow. “Pilot-ready” would overstate unverified
ownership/distribution rights, customer fit and cross-platform/runtime operations.
“Production-ready commercial software” would additionally imply operational and
support qualification that this campaign has not established.

## 10. Remaining blockers and optional work

| Category | Remaining issue / disposition |
|---|---|
| Critical scientific scope | No newly confirmed unresolved defect in the supported tested kernels; four stringent regional targets remain unmet. Restrict claims, return bounds/status and do not advertise universal certification. Unresolved topology/convention/chemical-model limitations remain explicit |
| Engineering | Current non-Linux runtime/wheel qualification, broader long-duration/customer-scale stress, uniform future typed errors if justified, and actual integration/support requirements remain. No automatic resume or hostile-input OS sandbox is claimed |
| Security | Point-in-time audits and finite fuzz/Miri/Memcheck scope; deployment quotas/permissions, future advisories and third-party binary supply chains require ongoing review. Preserved old research environments are not approved production runtimes |
| Licensing / critical release blocker | Contributor ownership/assignment, copied/adapted asset provenance, patent questions, dataset rights and the generic source-package contents need qualified review. External distribution and licensing changes require explicit authorization |
| Documentation | Supported local examples are executed; platform/customer-specific deployment procedures require evidence before new claims. Historical source links refer to retained repository evidence, not bundled datasets |
| Customer validation / critical commercial blocker | No paid pilot, documented purchaser demand, workload-specific acceptance criteria, support economics or procurement qualification. Commercial value remains a hypothesis |
| Optional future improvements | Profile-supported transport/batch improvements, broader parser fixtures or platform CI only when a real integration need justifies maintenance. Do not add speculative scientific features |

These are explicit follow-on gates and supported-scope limits, not hidden failures
or a request to publish. A naturally quiet host is required for any fresh controlled
competitor timing; the existing gate must not be weakened for a marketing number.

## 11. Reproducibility and deliverables

The campaign preserves source/dependency hashes, scientific constants, API inventory,
tool/advisory versions, numerical fixtures, original datasets and negative results,
every accepted commit, rejected experiments and failures, raw/local check logs,
benchmark receipts, model partitions/predictions, source-install commands and
package manifests. [BASELINE.md](BASELINE.md) is the incoming authority; individual
receipts bind working bytes as well as Git commits. The final evidence seal lists
deliverables and current hashes without rewriting historical receipts.

| Required deliverable | Location / evidence |
|---|---|
| Consolidated engine and Python integration | `src/`, `python/`, production feature selection, Rust/Python checks |
| Separated research and complete feature audit | PRODUCT_BOUNDARY, FEATURE_AUDIT, CONSOLIDATION |
| Scientific specifications and discrepancies | SCIENTIFIC_SPECIFICATION, REFERENCE_DISCREPANCIES |
| Independent numerical validation | NUMERICAL_ASSURANCE, `tests/numerical_assurance.rs`, rational oracle generator/fixture |
| Industrial benchmark suite | INDUSTRIAL_BENCHMARKS and measurement/profile/recheck controllers |
| Security, dependency and licensing audits | SECURITY_AUDIT, LICENSE_AUDIT, locked graphs, notices and SBOM |
| Platform and API contracts | PLATFORM_SUPPORT, API_CONTRACT, PRODUCTION_GUIDE |
| Customer and value analysis | CUSTOMER_USE_CASES, VALUE_MODEL, executable scenario model |
| Local commercial evaluation package | `evaluation/`, `build_evaluation_package.py`, local archive/validation receipt |
| Claims and final readiness | CLAIMS_REGISTER and this report |

Reproduction begins with the production guide and local evaluation README. The
clean-build controller records every command and uses existing offline caches;
missing cache entries are explicit preparation failures. Large historical archives
and research fixtures remain local/repository evidence and are not silently
relicensed or added to the customer candidate.

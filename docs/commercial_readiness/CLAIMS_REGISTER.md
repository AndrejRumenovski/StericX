# Evidence-backed claims register

This register controls wording for the local evaluation candidate. “Supported”
means the cited engineering/scientific evidence supports the stated scope; it is
not regulatory, legal or external scientific certification. **External publication
and distribution are not authorized.** No claim has customer approval, independent
third-party replication, commercial demand validation or legal clearance merely
because an internal check passes. Restrict wording to the exact scope below.

Reproduction commands and complete configurations live in the linked documents
and receipts. Source identities refer to the implementation/check provenance,
not an assertion that every later documentation commit changes the engine.
`2b568c63` is the historical controlled seal; `3d6be52d` is the security-patched
engine; `4af3fd3e` contains the bounded evaluation-buffer improvement. The final
report/manifest binds subsequent documentation and portability-only changes.

| ID / exact permissible wording | Status and approval | Evidence and configuration | Assumptions, scope and limitations | Reproduction / source |
|---|---|---|---|---|
| C01: “StericX is a native Rust molecular descriptor engine with Python and CLI interfaces.” | Supported; internal evidence review only | Executed production examples, Rust consumer, CLI and installed wheels | Defined production boundary; no general chemistry platform or solver claim | [API contract](API_CONTRACT.md), [guide](PRODUCTION_GUIDE.md); `13a15f50`, `3d6be52d` |
| C02: “Production builds can exclude legacy reaction-model and research-storage code.” | Supported | Production dependency graph, compiled module list, 74-test wheel checks in both variants | Rust defaults deliberately retain legacy compatibility; select no defaults/CLI explicitly. Python production excludes research | [Consolidation](CONSOLIDATION.md); `13a15f50` |
| C03: “All 128,021 specified historical outputs were reproduced exactly after dependency updates.” | Supported within restricted scope | Thirteen replay lanes, zero changes, sealed fixture/observer bindings | Those inputs, algorithms and serialized numeric/error outputs; not every possible input/platform | [Replay receipt](results/security/historical_exact.json), `replay_patched_dependencies.py`; `3d6be52d` |
| C04: “Certified continuous APIs provide numerical enclosures for specified hard-sphere union integrals and explicit unmet-target status.” | Supported within restricted scope | Rational analytical oracle, independent regional/profile checks, original stress replays and budget studies | Floating-point/model assumptions in specification; certificate is geometric, not chemical/physical certification. Four stringent regional targets remain unmet | [Numerical assurance](NUMERICAL_ASSURANCE.md); `b32321af` and preserved kernels |
| C05: “Independent analytical and invariance checks cover spheres, clipping, unions, extreme scales, frames and regions.” | Supported within restricted scope | 256 rational-oracle cases × three algorithms; seeded transformation/selection tests; 1,248 regional and 936 profile integrals | Independent mathematical reference implementation in this project, not external laboratory review or exhaustive proof over all inputs | `generate_numerical_oracle.py`, `cargo test --test numerical_assurance`; `b32321af` |
| C06: “Sterimol, buried-volume and regional results have explicit conventions and documented reference differences.” | Supported | Scientific specification and nineteen discrepancy families | B1 sampling, directional L, radii, metal/virtual centers, frame and atom policy matter. No universal reference agreement | [Discrepancy register](REFERENCE_DISCREPANCIES.md); `b32321af` |
| C07: “StericX validates and extracts supported external electronic results.” | Supported within restricted scope | Fresh 4,126 comparisons, 85 exact feature rows, seven canonical-export cases including one deliberate rejection | xTB 6.4.0 and documented canonical PySCF export; method/geometry/convergence requirements. Missing response properties remain absent | `recheck_electronic.py`, [specification](SCIENTIFIC_SPECIFICATION.md); `7c240fa6` with engine `3d6be52d` |
| C08: “The retained controlled six-thread legacy workload achieved 34,106.1 files/s.” | Supported within restricted scope | Original controlled host gates, exact workload and timing archive | Historical machine/configuration and repeated file workload only; not current customer throughput | [Baseline](BASELINE.md), original controlled controllers; `2b568c63` |
| C09: “The retained matched finite-grid workflow measured 110.67× relative to Morfeus and 99.99× relative to the DBSTEP occupancy-kernel workflow.” | Supported within restricted scope | Matched coordinates/radii/frame/grid/outputs and controlled repetitions | Separate comparator implementations and scope; not all features, certified integration, Python calls or quantum calculations | [Industrial benchmarks](INDUSTRIAL_BENCHMARKS.md), original competitor protocol; `2b568c63` |
| C10: “Historical free-ligand and metal-complex electronic extraction workloads measured 62,196.7 and 19,175.3 requests/s.” | Supported within restricted scope | Frozen electronic campaign timings and request panels | Extraction from saved output, not solving quantum chemistry; new single-artifact parser diagnostics are different workloads | [Baseline](BASELINE.md), electronic campaign receipts |
| C11: “A new diagnostic run processed one million repeated four-atom calculations in a median 5.70 seconds with six threads.” | Supported within restricted scope | Three native samples; same synthetic geometry, batches of 32, Ryzen 5600G | Busy host; one geometry repeated, excludes setup/JSON; no million-unique-molecule claim or competitor conclusion | [Raw industrial receipt](results/performance/industrial.json), `industrial_measure.py`; engine `3d6be52d`, controller `4af3fd3e` |
| C12: “The final local evaluator processed 100,000 mixed synthetic records in a median 24.92 seconds with about 33.2 MiB peak RSS.” | Supported within restricted scope | Three samples, five coordinate strings, one thread, chunks of 128, complete JSONL, byte-identical baseline outputs | Ordinary desktop timing, observed memory not a bound; complex single records/cell budgets can cost more | [Final adapter receipt](results/performance/final_adapter.json); `4af3fd3e` |
| C13: “A fixed 1 MiB output buffer reduced write calls from 10,003 to 82 and preserved exact results in the recorded evaluation experiment.” | Supported within restricted scope | Separate strace observations and four alternating timing pairs | Fixed chunk flush policy and this file workflow; not general filesystem performance | [Buffer experiment](results/buffer_experiment/summary.json), frozen before/after code; `4af3fd3e` |
| C14: “The evaluation runner retains ordered per-record failures and explicitly reports unmet certified tolerances.” | Supported within restricted scope | Eight adversarial workflows, chunk/thread equality, SIGINT prefix check | Fatal internal/I/O errors can stop processing; no automatic resume, hard resource sandbox, fsync or multi-file transaction | [Evaluation instructions](evaluation/README.md), `validate_evaluation.py`; `7c240fa6`, `4af3fd3e` |
| C15: “Core descriptor calculations and saved-output extraction run locally without a hosted account or molecular upload.” | Supported within restricted scope | Source audit, installed-wheel examples, CLI network-syscall trace, offline install/build commands | Tool/dependency preparation may download software; optional research controllers can use public network sources. Network namespace isolation was unavailable | [Security audit](SECURITY_AUDIT.md), clean-install receipts; `3d6be52d` |
| C16: “Known dependency findings in the scanned graphs were remediated against the recorded advisory snapshots.” | Supported within restricted scope | Before/after Cargo audit/deny and Python scans; advisory/tool versions preserved | Point-in-time scan, specified environments; old frozen research environment remains vulnerable and isolated from candidate. Not vulnerability-free | [Security audit](SECURITY_AUDIT.md); `3d6be52d` |
| C17: “Targeted parser fuzzing, Miri and Memcheck checks passed.” | Supported within restricted scope | Recorded bounded ASan campaigns, four Miri resource tests and one CLI Memcheck workload | Limited duration/inputs; initial fuzz corpus was not frozen. Does not prove all parser/FFI/SIMD paths safe | [Security evidence](SECURITY_AUDIT.md); `3d6be52d` |
| C18: “The locked Sonogashira electronic panel reproduces RMSE 0.7117 and R² 0.8526.” | Supported within restricted scope; research only | Original 390 observations/16 ligands/three family partitions, train-only preprocessing and locked ridge capacity | Includes substrate covariate; HOMO dominates; influential ligand-family composition; no external reaction-prediction generalization | [Experimental evidence](EXPERIMENTAL_EVIDENCE.md), all locked ablations; `a818928a`, `65a6453a` |
| C19: “Linux is runtime-tested; current Windows x86-64 and macOS ARM64 production targets pass cross-checks.” | Supported within restricted scope | Current local builds/tests and compile checks | Cross-checking is not linked binary execution or current platform-wheel validation; historical CI applies only to its own artifact | [Platform matrix](PLATFORM_SUPPORT.md), recorded target commands |
| C20: “The repository retains its existing MIT OR Apache-2.0 terms, and local artifacts carry dependency notices.” | Supported as a repository fact; no legal approval | Unchanged license bytes, package contents and 51-package native ledger | Does not establish sole ownership, patent freedom, dataset permissions or a right to relicense past versions | [License audit](LICENSE_AUDIT.md); `ec748833`, `3d6be52d` |
| C21: “StericX is a local commercial evaluation candidate within the defined scientific scope.” | Supported within restricted scope by internal assessment; external distribution blocked | Completed engineering/scientific evidence, local package and outstanding blockers in final report | No customer validation, purchasing commitment, production SLA or legal clearance | [Final report](FINAL_REPORT.md); final evidence manifest |

## Unsupported or prohibited wording

The following claims are **not approved** and must not appear as product promises:

| Claim | Classification / reason |
|---|---|
| “Universally 110× faster” or “always more accurate than Morfeus/DBSTEP” | Unsupported; different workloads, methods and conventions |
| “Complete scientific certification” or “certified chemical correctness” | Prohibited; numerical geometric bounds do not certify chemistry |
| “Predicts arbitrary reactions” or “independently validated pharmaceutical superiority” | Unsupported; restricted internal research result and preserved negative evidence |
| “Calculates quantum-mechanical electronic structure” | Prohibited for the extraction engine; external solvers originate those quantities |
| “Guaranteed customer savings/ROI” or “companies want to buy StericX” | Unsupported; no customer evidence, prices or measured workflow fractions |
| “Vulnerability-free,” “unhackable,” or “all inputs are memory bounded” | Unsupported; finite audits, parser budgets and host constraints |
| “Production validated on Windows/macOS” for this current artifact | Requires actual current runtime/wheel qualification; cross-checks are insufficient |
| “Regulatory approved,” “GxP compliant,” or “fit for clinical decisions” | Prohibited until a separate documented qualification exists |
| “All repository datasets are commercially redistributable” | Prohibited; unresolved/limited rights and explicit package exclusions |
| “Proprietary exclusive rights are already established” | Prohibited pending qualified ownership/legal review; prior open-source grants are not retroactively revoked |
| “A million unique molecules were benchmarked” | Prohibited; million-calculation workload repeats one geometry |

Any future claim must identify its input/settings, comparator, numerical meaning,
source/artifact identity, reproducible evidence and applicable permission review.
New measurement scope cannot silently replace a historical negative result or
promote a hypothesis into demonstrated customer value.

# StericX pilot qualification · 15 December 2026

**Technically pilot-prepared, legal/customer gates pending.** The restricted Linux artifact is verified locally. **NOT CLEARED FOR EXTERNAL DISTRIBUTION.** No outreach, upload of customer structures, publication, distribution, purchase or licensing change occurred.

## 1. Executive summary

StericX calculates steric and metal-centered features, summarizes supplied conformers and extracts supported saved electronic results. The proposed evaluation tests whether these operations reduce a real team's processing or reconciliation costs. The [support boundary](SUPPORTED_SCOPE.md) is a local Linux x86-64 deployment with explicit scientific settings. The highest-priority use case is repeated featurization of already prepared ligand ensembles.

The campaign preserved the [incoming baseline](BASELINE.md), audited source and distribution evidence, reproduced discrepancies, repaired a batch reader failure, built and tested the restricted package, and prepared discovery and acceptance documents. No descriptor kernel, scientific expectation, model, dependency lock or project license changed. The two changes outside this directory are a reader and its regression test in the evaluation adapter. No optimization was justified by the current evidence.

The remaining barriers are legal authority to distribute this artifact, independent assessment of suitability for a particular chemistry, customer need, agreed technical thresholds and workable support economics. This report authorizes none of those decisions.

## 2. Scientific assurance

| Fresh evidence | Interpretation |
|---|---|
| [128,021 historical outputs](results/exact.json), 13 lanes, zero differences | Exact preservation includes prior errors. It cannot establish chemical truth. |
| [Rational oracle tests](../../tests/numerical_assurance.rs), [fixture check](results/checks.json), [regions](results/regions.json), [profiles](results/profiles.json) | 256 cases × three methods = 768 enclosures, 1,248 regional and 936 analytical profile integrals. No invalid enclosures identified. |
| [Precision limits](results/limits.json) | All 18 earlier geometric totals met via the geometric method. All four original stringent regional targets still miss 1e−8 Å³. Even 1,048,576 cells leave a 0.000273483 Å³ total bound. Expose bounds and false status. |
| [Electronic and tool comparisons](results/comparisons.json), [portable records](results/portable.json) | 4,126 xTB comparisons, 85 exact integrated rows including a rejected response. Limited to documented xTB 6.4.0 and canonical PySCF exports. No solver accuracy claim. |
| [Scientific assurance](SCIENTIFIC_ASSURANCE.md), [standalone checks](results/validation.json) | Eight inferred topology disagreements persist. Explicit connectivity resolves the calculation failures. Preserve both B1 misses, directional L, H, radii, center-distance and frame differences. Clarify conventions before comparing. |

[Independent evaluation instructions](INDEPENDENT_EVALUATION.md) separate validated assertions, scientific differences, unsupported input, unmet precision and suspected defects. These are internal comparisons. Historical negative prediction, quantum, stereochemistry and external-reference results remain in the [indexed reports](results/reports.json). No general reaction prediction is offered.

## 3. Engineering reliability

[Regression evidence](results/checks.json) and [53 command receipts](results/commands.json) include the following overlapping suites.

- Rust passed 418 all-feature/all-target tests, 144 library-only configuration tests and 182 production CLI configuration tests. Rust 1.85.0 passed 182 CLI tests and the binding check. Strict Clippy, formatting and Python lint checks passed.
- The production and research wheels each passed 74 binding tests. The final path-remapped production wheel also passed 74. The general tools suite ran 156 tests with 13 reference-environment skips. Those 13 passed separately under pinned DBSTEP/Morfeus. Archive checks passed 59 and the value calculator passed three.
- [Batch repair](results/json_recovery.json) isolates deeply nested JSON failures seen on CPython 3.11 and rejects duplicate object keys. [Workflow checks](results/workflow.json) detected both a deliberately changed scientific result and reference corruption.
- [Reliability](RELIABILITY_REPORT.md) covers 1,047,816 repeated mixed rows over 150 s and [628,936 more](results/final_stress.json) over 90 s on the final wheel. No unexpected failures or reordering observed. Final peak parent RSS was 72,548,352 bytes. Keep allowance for worker growth, large electronic records and expanded output. File-limit and interruption controls require explicit recovery.
- [Security review](SECURITY_QUALIFICATION.md) includes fresh dependency scans, 506,015 ASan fuzz iterations, four targeted Miri tests and two Memcheck runs. No listed vulnerability in scanned production locks. These finite checks cannot exclude other defects or hostile-input denial of service.
- [Offline verification](results/package.json) exercised the CLI and clean virtual environments on CPython 3.11.15, 3.12.13, 3.13.14 and 3.14.4. Tamper and link tests rejected the modified copies. No Internet calls observed in traced installs or workloads. The installer used local Unix socket pairs. Removal and post-run integrity checks passed. Only the [tested Linux boundary](PLATFORM_QUALIFICATION.md) is proposed.

[Comparisons](results/comparisons.json) include 840 ordered results in a 56-geometry matched preflight and 11 standalone cases at a provisional 0.001 percentage-point criterion. A fresh timing attempt failed the unchanged host gate (0.274 busy and 0.107 I/O-wait cores). No new controlled ratio or proof of unchanged throughput. Retain the [historical evidence](BASELINE.md) for 34,106.1 files/s, 110.67× matched Morfeus workflow and 99.99× DBSTEP occupancy kernel only in those original settings. The final [10,000-record run](results/mixed1.json) and [comparison run](results/mixed4.json) have identical output hashes, different workloads and no controlled speed interpretation.

## 4. Licensing and intellectual property

[Source register](IP_REGISTER.md) covers 250 reachable pre-campaign commits, two aliases and public release records. The MIT notice and Git metadata do not establish chain of title. The original Cargo manifest already stated MIT OR Apache-2.0. Zenodo v0.3.0 metadata identifies MIT. Review actual deposits, off-Git and assisted contributions, employer interests, scientific table origins, third-party terms, runtime notices and patent scope. Preserve existing grants.

Use the [redistribution matrix](REDISTRIBUTION_MATRIX.md), [SBOM](results/sbom.json), [file manifest](results/manifest.json) and [legal brief](LEGAL_REVIEW_BRIEF.md) together. No repository archive, experimental dataset, external solver or research wheel belongs in this candidate. Even the restricted selection requires approval.

## 5. Commercial opportunity

The [ranked registry](PROSPECT_REGISTRY.md) prioritizes publicly documented phosphine descriptor, process chemistry and conformer workflows. These publications document workflow overlap. Purchasing interest remains unknown. The [business options](COMMERCIAL_MODEL.md) favor a fixed-scope integration and verification service, with limited maintenance if valuable. Existing permissive rights, cached features, incompatible conventions, upstream quantum runtime and internal engineering teams can eliminate the opportunity.

The [value calculator](CUSTOMER_VALUE_MODEL.md) shows a hypothetical 10× stage improvement produces 1.009× whole-workflow acceleration at 1% share and 5.263× at 90%. The base case never repays integration. The higher-frequency sensitivity can repay it only under its assumptions. No customer economics or purchase intent were observed.

## 6. Pilot preparation

Local archive only, retained outside tracked source at
`.stericx/pilot/candidate1/stericx-linux-x86_64-NOT-CLEARED.tar.gz`.
Size 1,782,652 bytes. SHA-256 `221b95c12e3b98a8a17be42051dc39338c9006af1af40380a149786aa910c08c`.
[Receipt](results/package.json) binds 34 payload files plus the manifest. [Native build](results/native.json) records individual hashes and source identity. No signing or public release.

- [Due diligence and rerun guide](TECHNICAL_DUE_DILIGENCE.md), [installation](INSTALL.md), [privacy](DATA_PRIVACY.md) and [integration demonstrations](INTEGRATION_GUIDE.md).
- [Local benchmark protocol](BENCHMARK_PROTOCOL.md), [pilot gates](PILOT_PROTOCOL.md) and [support plan](SUPPORT_POLICY.md).
- [Unsent introduction, overview, questionnaire, invitation, demonstration and proposal](DISCOVERY_MATERIALS.md).

## 7. Readiness classification

**Technically pilot-prepared, legal/customer gates pending** for a controlled evaluation of the specified Linux workflow. The step beyond the December evaluation candidate rests on an executable reviewer suite, customer-run local comparisons, bounded concurrent stress and recovery, verified installation/removal, reviewable release selection and explicit acceptance gates. It does not require a speed promise or unsupported chemistry. Restrict a future pilot to those tested boundaries. Decline workloads requiring unresolved precision, undefined conventions or untested deployment until separately qualified. No authorized pilot or customer validation has occurred.

## 8. Remaining human decisions

| Owner | Required decision and evidence |
|---|---|
| Owner and qualified counsel | Confirm authorship, assignments, AI-assisted portions, previous deposits, third-party, constant and data rights, notices and patents. Give a written decision tied to these hashes. |
| User | Separately authorize any outreach and any proposed delivery, audience and conditions. No automatic sending, sharing or license changes. |
| External computational chemist | Independently check equations, species, mapping, reference cases, discrepancies, precision and limitations for the proposed use. |
| Customer scientific, IT and security leads | Confirm a real bottleneck, private reference set, acceptable deployment, tolerances, resource limits and measured outcomes. Keep structures local. Sign or reject each mandatory gate. |
| Commercial parties | Negotiate scope, cost, confidentiality, liability, maintenance capacity and exit conditions. Record explicit customer acceptance separately from any purchase. |

Stop autonomous feature development here. The next decision is whether the evidence and economics justify an authorized discussion and a narrowly defined customer evaluation.

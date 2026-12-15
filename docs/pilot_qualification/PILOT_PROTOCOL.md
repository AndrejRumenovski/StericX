# Proposed controlled evaluation record

Status **unagreed**. All suggested thresholds are provisional discussion defaults. Blank fields are decisions to obtain. No submission of data, purchase, evaluation authorization or customer acceptance is implied.

## Before access

Record customer and developer leads [ ], scientific reviewer [ ], approved scope [ ], site [ ], dates and duration [ ], capped support effort, coverage and escalation route [ ]. Require artifact-specific legal and owner permission, a customer-approved local data plan and a separate decision on what may leave the site. Pin archive, wheel, CLI and harness hashes [ ], OS/CPU, RAM, Python, tools, thread affinity and resource quotas [ ]. If any prerequisite is missing, keep work internal.

Freeze a local, rights-cleared reference panel with ordinary, worst-size, boundary and deliberately invalid cases. Record distinct molecule and conformer counts, source bytes, row order and hashes locally. State sampling and exclusions before results. Agree on a second untouched panel for acceptance where practical. Do not exclude outliers post hoc.

| Scientific field | Agreement to record |
|---|---|
| Descriptor and interface | [Feature names, ordered columns, units, versioned schema, Rust/Python/CLI, transport and expected outputs] |
| Identity | [XYZ/SDF source, species, state, explicit bonds and indices, included atoms and molecules, metal and donor mapping, conversion precision] |
| Convention | [Axis, plane/sign, distance, L correction, B1 samples/phase, radii table and scale, H mask, region denominator, radius and density] |
| Numerical method | [Finite vs continuous, absolute volume tolerance, cell budget, per-region/profile requirements and handling of unmet targets] |
| Ensemble/electronic | [Coverage, ties, weighting and physical assumptions, solver and format version, method/basis, convergence, digest, spin channel and missing fields] |
| Truth criterion | [Reference implementation and version, independent analytical witnesses, agreed cross-tool comparability, absolute and relative limits in units per field] |

## Measurable gates

| Gate | Proposed measurement and decision rule |
|---|---|
| Integrity | Recompute all digests. Require exact manifest, approved environment and all synthetic tests passing, including expected negative cases. |
| Science | Compare all mandatory valid fields, with absolute error ≤ agreed absolute limit + relative limit × absolute reference. Record max, median, p95 and failures by subgroup. Propose zero unexplained out-of-tolerance rows. No universal numerical tolerance. Freeze distinct reference conventions in separate lanes. |
| Enclosures | Every agreed analytical answer inside its bounds. Require target_met=true for every mandatory tolerance. Count unmet jobs separately. Never substitute an estimate for a requested certificate. |
| Reliability | Propose one ordered outcome per input, zero silent drops, duplicates introduced by execution, crashes or hangs, and explicit expected failures. Measure valid success rate ≥ [ ], missingness ≤ [ ], repeated-run differences ≤ [ ]. Demonstrate interrupted-run detection and recovery. |
| Performance | Fix production-size batches and workers [ ], input mix [ ], elapsed scope [ ], warm/cold policy [ ]. Proposed one warm-up and five or more measured pairs in alternating order after admission. Require median throughput ≥ [ ] records/s, p95 batch time ≤ [ ] ms, peak process/tree memory ≤ [ ] MiB, late RSS trend ≤ [ ] MiB/hour over [ ] hours. Record total workflow separately. No controlled result if host gates fail. |
| Integration | Import declared formats without manual repair on [ ] fixtures. Check row keys, units, nulls and downstream schema, compare against signed reference and complete rollback within [ ]. |
| Privacy and security | Require authorized storage only, no unexpected network calls, no unintended logs or raw exports, verification and uninstall checks passed. Review all current vulnerabilities and exceptions with the customer. |
| Support and economics | Document response channel test, open issues, owner, actual integration hours, recurring maintenance and measurable value threshold [ ]. No assumed budget. |

## Disposition

Stop on integrity failure, unexpected egress, uncontained resource use or silent corruption. Preserve approved diagnostic evidence locally. Record root cause, changes, new hashes and a complete retest for any correction. A failed mandatory gate means rejection of that build for that scope. Missing agreement, incomparable references, blocked timing, unresolved mapping or incomplete runs mean inconclusive. Changing thresholds requires a new prospective protocol.

Attach one row per gate with [measured value, units, evidence identifier, exceptions, decision, approver, date]. Require all mandatory gates and explicit customer sign-off plus developer acknowledgment before calling a pilot successful. Record an independent purchasing decision, residual risk owner and end-of-evaluation disposition of data and access.

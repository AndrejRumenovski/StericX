# Discovery materials · unsent drafts

No outreach or file transfer authorized. Review recipients, wording and permissions independently before use. The introductory discussion requires no structures, proprietary results or installation.

## Introductory email

**Subject** — How do you check ligand descriptors across conformers?

Hello [name],

I’m investigating where computational chemistry teams spend time reconciling ligand descriptors across structures, conformers and tools. StericX calculates steric and metal-centered features locally and checks selected saved electronic results.

Would you be willing to describe one workflow and the step that costs your team the most time or rework? I’m especially interested in how you select the metal center, handle conflicting connectivity and verify numerical agreement. An approximate stage breakdown would be useful. Please keep structures and confidential project details internal.

Best,
[sender]

## Scientific overview

StericX is a Rust engine with a Linux CLI and Python interface. It accepts prepared coordinates and explicit mappings. A user can calculate directional Sterimol, count hard-sphere occupancy on a stated lattice, or request continuous volume bounds with a finite work budget. Regional volumes depend on the chosen frame. A result can have a valid interval while missing the requested tolerance. The tool summarizes supplied conformers and can extract features from supported GFN2-xTB 6.4.0 results and schema-1 PySCF exports. It does not generate quantum results or establish catalytic activity.

A useful comparison begins with the same structures, radii, hydrogen treatment, centers, axes, conformer policy and units. Historical topology and angular-sampling disagreements are known. Check them with the [scientific review](SCIENTIFIC_ASSURANCE.md) before comparing runtime. Internal reference tests do not establish agreement on a new customer's chemistry.

## Technical discovery questionnaire

1. Which decision uses the descriptors? Which descriptor, region or conformer statistic could change it?
2. Which tools, versions, scripts and defaults produce the current reference? Do you compare calculated features or reproduce a published table?
3. How many molecules, conformers per molecule and atoms per structure occur in a typical and a peak run? How often are descriptors recomputed?
4. How much time goes to preparation, quantum calculation, descriptor calculation, storage, modeling and human discrepancy review? Which stages could actually be replaced?
5. Where do bonds, donor identity, center, atom map, stereochemistry and plane orientation come from? What must happen if these are ambiguous?
6. Which radii, hydrogen mask, L correction, support sampling, radius, grid and reference precision are required? State tolerances in the units of each quantity.
7. How do you select conformers and weights? When are missing results, partial ensembles or unmet precision acceptable?
8. Which electronic programs, output formats and versions are relevant? How do you verify method, convergence and geometry identity?
9. Which OS, CPU, per-job resources, Python version, file/API interfaces, ordering and error schemas must be supported?
10. Which data must stay onsite? What restrictions apply to generated tables, logs, hashes, dependencies, support examples and retention?
11. What result would justify switching? What additional validation, deployment or maintenance work would justify paying? What would rule out a change?
12. Who would approve scientific equivalence, security, licensing, support scope, budget and final acceptance? What evaluation duration and evidence would each need?

## Technical evaluation invitation

**Subject** — Proposed local comparison on one agreed chemistry workflow

Hello [name],

If the workflow we discussed warrants a comparison, I propose agreeing on the reference settings and acceptance thresholds first. Subject to release approval, your team would run synthetic checks and then a representative local subset in your own environment. You could retain all structures and report only approved aggregate findings.

Would a review of numerical mismatches, runtime by stage, peak memory and integration effort answer your decision question? We can stop after the synthetic checks if the definitions or platform do not match.

Best,
[sender]

## Demonstration

Use [installation](INSTALL.md) and [the integration examples](INTEGRATION_GUIDE.md) on synthetic data. Show the metal frame, distances, angle labels and selected atoms. Change only the center distance for the free ligand. Inspect the failed input between two successes, a four-cell unmet interval and a missing electronic response. Export the CSV, inspect units and blanks, and compare a repeat with the same input digest. Ask which differences would change a real decision. Do not present diagnostic timings as promised throughput.

## Proposed engagement template

**Parties and authority** — [developer], [evaluator], [scientific approver], [security owner], [authorization and artifact identifier].

**Question and boundary** — [one decision], [descriptor families], [input and deployment boundaries], [explicit exclusions]. Attach the completed [pilot protocol](PILOT_PROTOCOL.md).

**Responsibilities** — Evaluator controls approved fixtures and environment, chooses the reference and signs off on interpretation. Developer supplies authorized local package, settings crosswalk, discrepancy triage and agreed handover. No external support access unless separately authorized.

**Milestones** — [setup date], [synthetic comparison], [customer-held evaluation], [review], [exit date]. Deliver [adapter, agreed test receipts, limitations, rollback procedure]. Specify permitted exports, retention and deletion, incident contacts and stop conditions.

**Commercial terms for negotiation** — [fees and expenses], [payment milestones], [included effort and change control], [indemnity and liability review], [existing license notices and rights in new work], [support window], [termination]. No offer or service commitment until signed.

**Close** — [pass, fail or inconclusive by gate], [exceptions], [decision and authorized signatures with date]. Technical acceptance and purchase are separate decisions.

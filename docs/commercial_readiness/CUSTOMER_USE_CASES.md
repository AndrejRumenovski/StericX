# Potential customer workflows and evidence

StericX is a local molecular descriptor engine for teams that already obtain
three-dimensional structures and, when needed, external electronic calculations.
The most credible initial evaluation is repeatable ligand/complex featurization
inside an existing computational chemistry pipeline. Customer demand, willingness
to pay, procurement requirements and operational savings remain unvalidated.
No company has been contacted and no customer interest is asserted.

Public sources were reviewed on 2026-12-07. They establish that these workflows
exist; they do not establish that descriptor computation is their dominant cost
or that their authors need StericX. Published results belong to those workflows,
not to StericX. Their datasets are not included in the evaluation package.

| Workflow / intended evaluator | Public evidence and existing approach | Potential StericX role | Scientific and integration requirements | Cost hypothesis / adoption barriers |
|---|---|---|---|---|
| Ligand-library screening; catalysis and process-chemistry informatics teams | [Kraken](https://doi.org/10.1021/jacs.1c09718) reports calculated descriptors for 1,558 organophosphorus ligands and property models for a much larger virtual library | Recompute steric panels, explicit metal geometry and supported extracted electronic quantities across supplied structures | Preserve donor mapping, conformers, radii, center definitions and method provenance; reconcile the registered Kraken disagreements | Repeated geometric computation may benefit; generating/optimizing structures can dominate. Existing libraries may already be adequate. This is a workflow-fit hypothesis |
| Automated conformer descriptor pipelines; computational chemists | [AQME QDESCP](https://aqme.readthedocs.io/en/latest/Modules/qdescp.html) describes conformer preparation, xTB optimization, Morfeus descriptors and ensemble weighting | A bounded local featurization stage after geometry preparation, with explicit failed records and ensemble summaries | Match selection and populations; distinguish supplied weights from justified thermodynamic populations; supported xTB outputs only | Kernel savings must be discounted by optimization, conformer generation and transport costs. StericX does not replace those upstream stages |
| Metal-coordinated catalyst studies; organometallic research teams | [Short et al., 2023](https://doi.org/10.1039/D3CY00083D) describe a CSD-based ligand workflow with geometric/electronic descriptors and quantum calculations | Explicit-center distances/angles, bite angles, regional occupancy and radius profiles | Correct metal/ligand partition, donor and frame indices, unsupported-element handling, explicit error budgets | Reusable geometry preparation and batch computation may help; atom mapping and structure quality are substantial integration work. CSD access/redistribution rights remain separate |
| Molecular ML preprocessing; scientific data-engineering teams | [RDKit documentation](https://www.rdkit.org/docs/GettingStartedInPython.html) provides descriptor-table workflows; [Morfeus](https://digital-chemistry-laboratory.github.io/morfeus/api/morfeus.html) supplies geometry-focused features | A selected three-dimensional feature table with schema, units, provenance and missing-value handling | Maintain row identity; reject invalid geometry; training-only preprocessing and grouped validation belong downstream | Useful when these descriptors answer a scientific question; no evidence of general improvement in predictive accuracy or arbitrary drug-discovery workflows |
| Flexible-ligand ensembles; conformational-analysis teams | [Morfeus conformer tools](https://digital-chemistry-laboratory.github.io/morfeus/conformer.html) explicitly discuss symmetry pruning and population caveats | Compute descriptors for supplied conformers and aggregate with documented weights | Conformer identity, adequate sampling, energy/method/temperature compatibility and degeneracy assumptions | Batch throughput can reduce this stage; it cannot correct an incomplete ensemble or physically inappropriate weights |
| Private on-premises pipelines; industrial software integrators | Established local Rust/Python/CLI integration patterns, demonstrated by this campaign's executed examples | Offline descriptor SDK/CLI and streaming local evaluation reports | Linux/runtime compatibility, failure handling, filesystem policy, reproducible installs, legal approval and a support contract | Data locality is implemented; enterprise purchasing demand and support cost have not been measured. Windows/macOS runtime qualification remains necessary before promises |

## Alternatives and boundaries

Morfeus offers a broader molecular-feature ecosystem, including descriptors that
StericX does not implement. DBSTEP is a relevant established steric alternative;
the retained matched comparison concerns its occupancy workflow, not every
DBSTEP capability. RDKit offers extensive molecular graph and cheminformatics
operations. Existing internal scripts or precomputed libraries can be the least
costly option when computation is infrequent. None is displaced merely because
StericX has a faster measured subtask.

xTB, PySCF and ORCA supply electronic structure calculations; StericX extracts
supported external results and validates correspondence/provenance. It is not a
quantum solver. Solver access and commercial terms are independent: for example,
[FACCTs](https://www.faccts.de/orca/) distinguishes ORCA academic/personal access
from commercial licensing. The local evaluation bundle includes no solver.

## A useful eventual customer evaluation

After rights review and explicit authorization for any distribution, ask an
evaluator to choose an existing, scientifically appropriate descriptor step and
run the local package on their own machine. Record current definitions and error
policies before comparing results. Measure full pipeline and descriptor-only
time, peak memory, failed records, integration effort and acceptable numerical
differences. Keep molecular data local; share only a deliberately reviewed report
if the evaluator chooses to do so.

Acceptance criteria should come from that workflow: successful atom mapping,
stable output schema, defensible numerical agreement, adequate throughput and
an affordable maintenance burden. This campaign supplies the technical means to
run that evaluation. It does not supply customer validation, a sales forecast,
pricing evidence, a regulated-use qualification or a guaranteed return.

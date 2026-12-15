# Local review instructions for a computational chemist

The kit is an internal independent-reference exercise. An external reviewer has not certified it. Review [scope](SUPPORTED_SCOPE.md), definitions, then the formulas and witness construction in validate.py before examining observed outputs. All example geometries are constructed in code except the original idealized PH3 fixture with a separately generated PySCF export. Its hashes and source are in data/PROVENANCE.json in the kit. No historical structure libraries are required.

From the verified extracted candidate, use the interpreter installed per INSTALL.md, with Python optimization disabled.

~~~sh
$PY validate.py validation
$PY workflow_test.py ./stericx recovery
~~~

In a source checkout use an installed wheel and set PYTHONPATH to the absolute docs/commercial_readiness/evaluation directory. Run the scripts under docs/pilot_qualification/kit and give workflow_test.py the production CLI path. Use fresh output directories for each run. The first source invocation incorrectly looked for examples beside the script. It now resolves their location from the imported generator. [Failure record](results/checks.json).

The JSON [validation report](results/validation.json) names each check, category, observations and outcome. The two-carbon axial case has a direct support solution. The half-degree witness has minimum support equal to the sphere radius. A radius-0.05 ball is completely inside one metal-fixture P sphere or completely outside all free-fixture spheres. Thus 4πR³/3 or zero and its equal fractions give 26 analytical tests independent of the engine. The weighted mean and HOMO controls compute expected values from supplied weights and orbital occupations. These controls test calculations, without validating chemical realism.

- **validated** means the stated assertion passed on this fixture.
- **convention_difference** preserves two quantities that should differ.
- **unsupported_input** and **expected_rejection** pass only on explicit handling.
- **unmet_precision** passes only when the expected false status and bounded result are preserved. Reject that result for a workflow requiring the tighter tolerance.
- **defect_investigation** or a missing/partial report requires investigation. Record fixture hash, build, command, expected convention, output and reproduction before assigning cause. Do not loosen a gate to obtain a pass.

[Workflow controls](results/workflow.json) test intentional perturbation, corrupt reference detection, mixed outcomes and CLI defaults. The optional [reference protocol](BENCHMARK_PROTOCOL.md) compares installed Morfeus and DBSTEP on matching local inputs. [Historical evidence](SCIENTIFIC_ASSURANCE.md) covers larger independent rational, electronic and topology panels. These require separate access and rights review. Ask the reviewer to repeat on their own mapped structures, construct independent reference cases, inspect all discrepancies and sign a dated, limited opinion or record objections.

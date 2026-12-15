# Private integration examples

Use the extracted kit with a local environment and fresh destinations. The six assertions in examples.py exercise the installed API. The [validation result](results/validation.json) also checks rejection of an altered XYZ binding.

~~~sh
$PY examples.py examples-out
$PY synthetic_inputs.py requests.jsonl --calculations 100
$PY benchmark.py requests.jsonl rows --threads 2 --batch 32
$PY table.py rows/results.jsonl features.csv
~~~

| Workflow | Concrete integration and review |
|---|---|
| Ligand screen | examples.py uses calculate_files on two generated XYZ files and a missing path. Check each error before reading a result. For independent requests, adapt free_request in synthetic_inputs.py with actual coordinates, donor, three neighbors and plane. Record the exact requested settings and validate element labels. |
| Process or catalyst chemistry | metal_request specifies the central Pd index, state, ligand instances, donor list, atom selection and frame. Verify 2 Å distances and 90°/180° angles in the analytical example. Replace the full mapping for real input. A free virtual axis is a separate experiment. |
| Conformer library | Ensemble.from_xyz_string groups conformers of one mapped species. examples.py checks both arithmetic and supplied 1:3 weighted means. Use weights supported by evidence, declare incomplete coverage and keep states separate. Do not split an ensemble and average batch means. |
| Numerical preprocessing | Table export streams numeric features, units and positional status. Blank means missing or unusable. Join identities from protected input by index and partition by frame and electronic method before modeling. No imputation or prediction. |
| Saved quantum output | examples.py assembles an original PH3 export, verifies occupied orbital energies and absent response and writes electronic_request.json. Preserve exact XYZ bytes, hash, method, convergence and atom identity. Read an existing xTB 6.4.0 job only with its required provenance, JSON and logs. No solver launch. |

With approved optional NumPy and RDKit already installed in a separate environment, run the following from the same directory. The demonstration embeds trimethylphosphine with a fixed seed, uses Molecule.from_rdkit, then exports a finite float64 L/B1/B5 vector. It does not assert a physical minimum.

~~~sh
$OPTIONALPY table.py rows/results.jsonl optional.csv --rdkit-demo
~~~

For direct Python batching use the following with the kit directory on the import path. Keep inputs bounded. Dictionary schema rejection can fail a whole native batch. benchmark.py uses per-record retry and isolates invalid lines. Complete processing does not imply every row passed.

~~~python
import stericx
from synthetic_inputs import free_request, metal_request

for result in stericx.molecular_features([free_request(), metal_request()], threads=2):
    if "Err" in result:
        raise ValueError(result["Err"])
    row = result["Ok"]
    print(row["identity"], row["features"]["steric.grid_vbur"])
~~~

For file-oriented work after examples.py run `./stericx descriptors examples-out/synthetic_a.xyz --donor-index 0 --reference-index 1 --center-distance 2.28 --format json`. The CLI defaults to bond-axis L and summarizes three volume frames. The integrated example returns raw coordination L and one explicitly selected volume frame. Compare like definitions only.

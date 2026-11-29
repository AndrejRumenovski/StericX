# Descriptor relevance and numerical uncertainty

The tested geometry contains predictive associations in some retrospective tasks,
but tighter integration does not consistently improve prediction. Conformer
variation is usually much larger than total-volume integration uncertainty.
Regional extrapolation can nevertheless amplify small numerical differences into
large prediction changes. These two findings must be reported together.

## Definitions, units and physical scope

Every molecular geometric quantity is calculated by the existing Rust engine.
The research adapter calls its ensemble, coordination, Sterimol, continuous-volume,
regional-volume and radius-profile interfaces. Python reduces those outputs and
fits statistical models; it does not reimplement molecular integration.

The virtual metal is 2.28 Å opposite the sum of the three P–neighbor unit vectors.
Volume uses the existing radii with scale 1.17, excludes H, and measures the union
of atom balls inside a sphere centered on that virtual metal. Sterimol includes H.
The arrangement is a reproducible free-ligand convention, not an optimized
metal–ligand complex or an experimentally observed catalytic intermediate.

| Quantity | Definition | Meaning and limitation |
|---|---|---|
| L, B1, B5 | Existing coordination-axis Sterimol extent and transverse minimum/maximum widths, Å | Molecular size along/across a virtual coordination axis. Historical finite-angle convention is retained in models; continuous raw-L diagnostics are also saved. |
| Total buried volume | 100 V(R)/(4πR³/3), R=3.5 Å, percentage points | Fraction of the chosen coordination sphere occupied by atom balls. Depends on geometry, radii and virtual center. |
| Pyramidalization p | Absolute scalar triple product of three donor–neighbor unit vectors; native Morfeus-compatible acute-pyramid correction p→2−p when mean signed out-of-plane angle is negative | Dimensionless local donor shape, not an electronic energy or an independent assignment of P chirality. |
| Quadrant/octant occupied volumes | Integrals of the same atom union over signed half-space sectors, Å³ | Directional crowding in a chosen donor-neighbor frame. Raw bins are retained for all three possible neighbor frames. |
| Regional feature panel | Minimum/maximum quadrant volume, maximum adjacent-quadrant absolute difference, minimum/maximum octant volume, and mean within-frame population SD of octant occupied fractions | First five units Å³; last unit percentage points. Extrema span all three frames; adjacent differences wrap around the four quadrants. These measure concentration/asymmetry without asserting correspondence between unrelated ligands' compass directions. |
| Radial occupied fraction | 100 V(R)/(4πR³/3), R=3, 3.5, 4, 4.5 Å | Near/far crowding around the same virtual center. First source conformer only in the registered radius comparison. |
| Shell occupied fraction | 100 [V(R₂)−V(R₁)]/[4π(R₂³−R₁³)/3] for consecutive radii | Occupancy in successive shells, averaged over three numerical frames. Nested occupied volume is monotone; occupied **fraction** need not be. |
| Ensemble statistics | min, max, arithmetic mean, population SD, max−min | Every retained enumerated state has equal weight unless an explicit energy model supplies weights. Coverage-dependent extrema do not estimate equilibrium populations. |
| Boltzmann mean | Σ wᵢdᵢ, wᵢ ∝ gᵢ exp[−(Eᵢ−Emin)/(RT)], gᵢ=1 | A conditional energy-model statistic. Electronic energies omit entropy, solvent and catalyst binding contributions. |

Lower regional occupancy corresponds to more geometrically accessible space in
that sector. It is not a measured approach rate or a reaction trajectory. The
features were defined before model fitting; no outcome-selected directions or
radii were added. Reflection/uniform-region tests, independent arithmetic checks
of native ensemble statistics, historical rotation tests and continuous regional
oracle tests protect the mathematical reductions. Common rotations of molecule
and attached frame preserve the geometry; arbitrary frame choice can still change
raw bins. No new generic descriptor engine was introduced.

## Precision relative to chemistry

Across 1,432 original non-QPhos conformers, the absolute finite-grid versus
certified total-volume difference has median **0.03564** and maximum **0.25168**
percentage points. The maximum certified total bound is **0.02784** percentage
points at the 0.05 Å³ target. Across 78 complete descriptor panels, the median
within-ligand volume SD is **2.922** percentage points (maximum 16.870), and median
L SD is **0.482 Å**. The panel includes 401 for diagnosis, but 401 is excluded from
the main experimental models. Independent coordinate-derived connectivity agrees
for all 1,432 geometries; large conformer ranges are not attributed to uncorrected
atom permutations.

The three preselected first states, IDs 21, 79 and 80, were recalculated at
0.005 Å³. Total fractions change by −0.00686, −0.00606 and −0.00669 percentage
points, respectively; new total bounds are approximately 0.00278 percentage
points. The largest profile-feature change is about 0.0124 percentage point.
This three-state diagnostic is not evidence for a globally high-precision model.

Experimental uncertainties are incompletely known. Heck triplicate SDs span
0.00721–0.30148 kcal/mol; PHOSS reports 0.1-point rounding without a complete
measurement-error model. Numerical volume errors and response errors have
different units; their raw magnitudes cannot be compared directly. Source
response discrepancies remain documented in `results/data_quality.json`.

| Dataset | B finite-grid RMSE | B certified-total RMSE | Regional grid RMSE | Regional certified RMSE |
|---|---:|---:|---:|---:|
| Suzuki, kcal/mol | 1.90950 | 1.90966 | 22.77494 | 16.46570 |
| Heck, kcal/mol | 1.34019 | 1.34023 | 2.33924 | 1.74907 |
| PHOSS C, percentage points | 28.28650 | 28.27962 | 28.12221 | 43.65193 |
| PHOSS D, percentage points | 21.73250 | 21.73308 | 21.71951 | 22.00402 |

Replacing only total volume makes negligible predictive changes here. Replacing
regional integration can make large, inconsistent changes: improved numerical
accuracy does not rescue the statistical problem. Small within-training feature
variation, collinearity and extrapolation make the regional models unstable.

For each frozen ridge fit, a conservative input-only bound is
|δŷ| ≤ Σ |βⱼ/sⱼ| εⱼ, where β is the standardized coefficient, s the training
scale, and ε the certified feature error. Region extrema are 1-Lipschitz;
adjacent differences have bound 2ε; fraction SD has bound 100ε/V_octant.
This does **not** bound changed training data, retuned coefficients, experimental
error or molecular geometry error.

| Dataset | Largest conditional B certified error | Largest conditional regional-single error |
|---|---:|---:|
| Suzuki, kcal/mol | 0.00186 | 1.92687 |
| Heck, kcal/mol | 0.00288 | 0.16453 |
| PHOSS C, percentage points | 0.02664 | 20.22536 |
| PHOSS D, percentage points | 0.01073 | 1.31624 |

Thus total-volume precision is a minor limitation for these particular fitted
models, while a blanket statement that numerical error never matters would be
wrong. Higher-precision calculations on all regional extrapolation cases were
not used to tune away unfavorable predictions.

## Budget failures and preserved evidence

Nine first-state profile integrations (three frames each for 104, 327 and 340)
exhausted 1,048,576 cells at 4.5 Å. Their 0.060–0.071 Å³ total bounds exceeded
the target. They remain failed in `native_mapped_v1`; the original 131-observation
complete-case fits remain in `models_v1`. A locked retry doubled only the cell
budget to 2,097,152, keeping the 0.05 Å³ requirement. All nine then passed.
Only these profile fields were merged into `native_complete_v2`, with exact
conventional-descriptor assertions. The final models use 137 observations.
This coverage correction occurred after the first retrospective fit and is
disclosed in the amendment ledger. It does not restore blindness.

The four historical stringent 10⁻⁸ Å³ regional-budget failures remain retained.
Their much tighter target is not needed for this experimental comparison; no
production algorithm or validation threshold was changed to eliminate them.
Raw integrals, bounds, cells, timings and all reductions are frozen. See
`analyze_precision.py`, `results/numerical_comparison.csv`, and
`results/precision_summary.json`.

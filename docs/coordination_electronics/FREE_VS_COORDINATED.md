# Free versus coordinated representations

All descriptor calculations below use Rust. Matched ligand identity and occupancy
policy are held explicit. Lengths are Å and buried-volume changes are percentage
points (pp), not percent relative error. Full per-feature absolute/relative
differences, regions, profiles and certificates are in the evidence archive.

## Published matched geometries

For 16 eligible ligands, free structures use a virtual center 2.28 Å from P;
coordinated structures use the actual Pd position and only ligand L1 occupancy.
Both use R=3.5 Å, density=0.001 Å³, 1.17-scaled radii without H for volume,
and raw L/B1/B5 with unscaled radii and H. A chemically mapped donor neighbor
defines the plane; regional axes are not independently optimized to improve a fit.

| Comparison | Mean absolute ΔL | Mean absolute ΔB1 | Mean absolute ΔB5 | Mean absolute Δ%Vbur | Maximum absolute Δ%Vbur |
|---|---:|---:|---:|---:|---:|
| Published free → PdL | 0.1643 | 0.1286 | 0.0698 | 3.5489 | 5.0678 |
| Published free → PdL2, L1 only | 0.2052 | 0.1500 | 0.0694 | 0.9104 | 4.0743 |
| GFN2 relaxation of free, n=3 | 0.0203 | 0.0513 | 0.0635 | 0.4061 | 0.5870 |
| GFN2 relaxation of PdL, n=3 | 1.0060 | 0.5397 | 0.3782 | 5.3982 | 11.0674 |
| GFN2 relaxation of PdL2, n=3 | 0.7092 | 0.0475 | 0.1296 | 6.1595 | 7.7741 |

These are representation differences, not isolated causal effects of coordination.
Pd–P distances differ from the virtual convention; the actual Pd direction differs
from the P-substituent-derived virtual direction by 0.10–13.90° (PdL) and
0.05–9.61° (PdL2). Optimization also changes method and physical environment.

A secondary control extracts each coordinated ligand without relaxation and
recomputes it with the same virtual-center rule as the free ligand. On the same
390 observations and nested folds, PdL steric RMSE changes from 1.5444 to 1.5136;
PdL2 changes from 1.3827 to 1.5806. This shows that center/axis convention is part
of the predictive comparison. It does not establish which species is present
experimentally. These controls were added after the primary analysis and are
labeled secondary in `axis_controls_v1/prefit_lock.json`.

The old free-ligand interface adds 0.40 Å to L and averages volume over three
donor-neighbor planes. Its separately replayed model gives RMSE 1.76965 versus
1.76947 for the new one-plane raw-L control. The constant L offset is absorbed by
the intercept/scaling; the small remaining difference is consistent with finite
grid orientation effects. Existing behavior was not changed.

## Experimental chelate and ancillary occupancy

For Ni(dppe)Cl2, the first mapped P axis gives:

| Geometry | dppe-only %Vbur | Chloride-only %Vbur | All-nonmetal union %Vbur |
|---|---:|---:|---:|
| Crystal C150 | 53.7807 | 32.9593 | 80.8849 |
| Crystal C293 | 53.4628 | 32.9569 | 80.7026 |
| Crystal A150 | 53.4861 | 32.8370 | 80.6245 |
| GFN2-relaxed C150 | 54.4569 | 34.1292 | 81.4824 |

The union is smaller than the sum because sphere volumes overlap. The metal
contributes no occupancy. Chloride-only Sterimol is missing because the defined
P axis donor is excluded from that selection; volume remains meaningful.
Both P axes, all regional descriptors and 2.5/3.5/4.5 Å profiles were calculated.

Using the same crystal-derived dppe coordinates with a virtual center gives
49.0828% occupancy. This is an axis/center control, **not an experimental free-dppe
geometry**. An isolated-dppe GFN2 optimization converged but generated a new
distance-inferred P–P graph edge (2.742 Å versus 2.943 Å initially). It remains
excluded as an unresolved topology-screen conflict; the distance alone does not
prove a covalent P–P bond. No false free-versus-bound experimental pair is claimed.

## Conformational and numerical variation

Forty admitted newly generated PdL states cover 15 ligands. Across these small,
incomplete sets, the mean within-ligand range is 0.576 Å in L, 0.292 Å in B1,
0.259 Å in B5 and 4.795 pp in occupancy; the largest occupancy range is 21.806 pp.
These are ranges of sampled models, not equilibrium distribution widths.

Independent Morfeus volume calculations on 80 matched represented geometries
differ by mean 0.0164 pp and maximum 0.0460 pp. Different lattice phases and
orientation conventions prevent exact-grid equivalence. This inter-code
agreement is not itself a rigorous error bound. It is nevertheless much smaller
than many preparation/conformation changes observed here.

The initial 12,000-cell certified runs retained valid intervals but reached the
requested 0.5 Å³ tolerance for only 2/18 Lu total-volume cases. A separately
recorded 200,000-cell refinement reached all total/regional targets in all 44
Lu/Ni requests and all their radius profiles. New intervals nest inside the old
ones; predictive finite-grid features are exactly unchanged. The maximum refined
total percentage half-width is 0.27841 pp. Certificates bound numerical integration
for the chosen spheres, not the physical validity of the geometry or radii.

Regional occupancies and accessibility depend on the chemically declared frame.
They must not be compared across unmatched atom numbering or reflected axes.
Crystal handedness, sparse conformer sampling, missing explicit solvent and
possible secondary Pd contacts remain larger scientific limitations than the
typical finite-grid discrepancy. No universal coordination-induced change is
inferred from this selected phosphine series.

# Coordination chemistry and scope

This campaign investigates representations of ligands in specified environments.
It does not identify the active catalyst from predictive correlations. A crystal,
an isolated gas-phase model, a resting state and a rate-controlling transition
state are different kinds of evidence.

## Investigated families

| Family | Chemical assignment used | Purpose and limitation |
|---|---|---|
| Free trialkylphosphines PR3 | Neutral singlet, trivalent P donor | Matched reference for the published phosphine series |
| Published PdL | Neutral Pd(0), d10, singlet calculation hypothesis; one declared P donor | Under-coordinated model of a ligand environment; solvent, substrate, secondary contacts and aggregation are absent |
| Published PdL2 | Neutral Pd(0), d10, singlet calculation hypothesis; two monodentate P donors | Distinct bis-ligated representation; not another conformer of PdL |
| Experimental Ni(dppe)Cl2 | Neutral Ni(II), d8; chelating neutral dppe and two chloride anions; CN4 | Deposited molecular structure with slightly distorted square-planar coordination; singlet is a new computational assumption, not a spin measurement from diffraction |
| New relaxed/source-seeded and ETKDG-seeded complexes | Same explicit formula, charge and spin as the corresponding model | Hypothetical gas-phase models, admitted only after structural checks |

Phosphine substitution affects both space around the metal and the electronic
interaction with it. Denticity also constrains donor directions: dppe's two P
atoms share one ligand instance, whereas PdL2 contains two independent ligands.
The familiar separation into steric and electronic parameters is useful but does
not make them experimentally independent. The classic parameter framework is
described by [Tolman](https://doi.org/10.1021/cr60307a002).

The Pd families were selected because the same ligand identities have published
free, mono-Pd and bis-Pd coordinates and experimental Sonogashira rate tables.
These structures support a controlled representation comparison, not an assertion
that bare PdL is the species present in the measured reaction.
[Lu et al.](https://doi.org/10.1039/D2SC00174H)

There is direct mechanistic reason to keep coordination states distinct.
Dispersion-corrected calculations on phosphine-supported Pd oxidative addition
show ligand-dependent pathways involving different ligation states, dissociation,
substrate association and product geometries. Solvation and dispersion can alter
their ordering. This motivates explicit environments and prevents interpreting
PdL/PdL2 electronic-energy differences as conformer populations.
[McMullin, Fey and Harvey](https://doi.org/10.1039/C4DT01758G)

The Ni example provides an experimentally deposited chelate and ancillary-ligand
test rather than another unverified monophosphine construction. The source reports
three structures, C(150 K), C(293 K) and A(150 K). Its unusual short ethane C–C bond
remains a source uncertainty. Hydrogen coordinates use a riding model. Different
crystals have opposite chelate handedness; their comparison is not evidence of a
temperature-driven interconversion.
[Davison et al.](https://doi.org/10.1107/S0108270101003961)

Ni oxidation state and ligand environment cannot be inferred from the element
alone. In-situ phosphine-complex identification requires more information than a
nominal precursor label, as illustrated by the experimental/computational study
[Using JPP to Identify Ni Bidentate Phosphine Complexes In Situ](https://pmc.ncbi.nlm.nih.gov/articles/PMC8937619/).
Here fixed-geometry singlet/triplet calculations test method sensitivity; they do
not establish all relevant Ni spin states or a catalytic cycle.

## Preparation rules

`ComplexDefinition` requires metal element/index, total charge, positive
multiplicity, electronic-state provenance, declared coordination geometry,
structure origin and a complete disjoint ligand partition. Every ligand has an
identity, instance, role, atom indices and donor indices. Oxidation state is
optional only when explicitly unresolved; charge and multiplicity are never
guessed. Electron parity, atom bounds, metal identity, donor coincidence and
partition consistency are validated in Rust.

Chemical admission additionally uses source graph isomorphism, explicit atom
correspondence, stereochemical comparison, metal–donor distances and unintended
contact screens in the preparation scripts. A valid API request does not certify
a chemically meaningful species. Coordination number counts **declared donors**;
it is not an automatic bonding or hapticity detector. Broad distance screens
reject suspect models but do not prove metal–ligand bonding.

Single-ligand, all-investigated-ligand, ancillary-only, all-nonmetal and explicit
include/exclude selections are separate. The central metal is always excluded
from ligand occupancy. The union of atom spheres is calculated once; ligand
volumes are not added when they overlap. Donor distances and bite angles refer to
the complete declared complex regardless of the selected occupancy subset.

The source registry, free/coordinated comparison and quantum study retain these
assignments and limitations for each structure. No result here justifies a common
oxidation state, spin multiplicity or active species across all catalysts.

//! Explicit metal-centred geometry and atom policies around the validated kernels.
//!
//! No oxidation state, multiplicity, donor bond, ligand identity or active catalyst
//! is inferred. Atom indices are zero-based and refer to the original geometry.
//! This module validates a declaration; it cannot establish chemical correctness.

use crate::geometry::{
    AtomicSphere, BuriedVolumeCalculator, BuriedVolumeConfig, CertifiedRadiusProfile,
    CertifiedRegionalVolumeResult, CertifiedVolumeOptions, DescriptorError, Molecule,
    RegionalBuriedVolume, SterimolCalculator, SterimolParams,
    sphere_union_volume_certified_radius_profile, sphere_union_volume_certified_regions,
};
use glam::Vec3;
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum StructureOrigin {
    Experimental,
    PublishedComputation,
    GeneratedModel,
    SimplifiedModel,
    Hypothetical,
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum LigandRole {
    Investigated,
    Ancillary,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LigandDefinition {
    pub identity: String,
    /// Unique occurrence identifier; two copies of one ligand have different IDs.
    pub instance: String,
    pub role: LigandRole,
    pub atom_indices: Vec<usize>,
    /// Explicit atom-centred donors. Haptic/bridging coordination needs a different
    /// representation and must not be encoded as a guessed single donor.
    pub donor_indices: Vec<usize>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ComplexDefinition {
    pub identity: String,
    pub metal_index: usize,
    pub metal_element: String,
    pub formal_charge: i32,
    pub multiplicity: u32,
    /// None means explicitly unresolved, never inferred from formal charge.
    pub oxidation_state: Option<i32>,
    pub electronic_state_provenance: String,
    pub coordination_geometry: String,
    pub origin: StructureOrigin,
    pub provenance: String,
    /// A disjoint, complete partition of every atom except the central metal.
    pub ligands: Vec<LigandDefinition>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum AtomSelection {
    Ligands {
        instances: Vec<String>,
    },
    AllInvestigated,
    Ancillary,
    AllNonMetal,
    Explicit {
        include: Vec<usize>,
        exclude: Vec<usize>,
    },
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct MetalFrame {
    pub donor_index: usize,
    /// Atom defining the XZ plane together with the donor and metal.
    pub plane_index: usize,
}

#[derive(Clone, Debug, Serialize)]
pub struct DonorDistance {
    pub donor_index: usize,
    pub ligand_instance: String,
    pub distance_angstrom: f64,
}

#[derive(Clone, Debug, Serialize)]
pub struct CoordinationAngle {
    pub donors: [usize; 2],
    pub degrees: f64,
    /// A bite angle only when both donors belong to the same ligand instance.
    pub is_bite_angle: bool,
}

#[derive(Clone, Debug, Serialize)]
pub struct CoordinationGeometry {
    pub coordination_number: usize,
    pub distances: Vec<DonorDistance>,
    pub angles: Vec<CoordinationAngle>,
    /// RMS deviation of the sorted six angles from `[90,90,90,90,180,180]`.
    pub square_planar_angle_rms_degrees: Option<f64>,
    /// RMS deviation from acos(-1/3), for four explicit donors only.
    pub tetrahedral_angle_rms_degrees: Option<f64>,
    pub linear_deviation_degrees: Option<f64>,
}

/// A validated declaration, borrowing its source coordinates and metadata.
pub struct MetalComplex<'a> {
    molecule: &'a Molecule,
    definition: &'a ComplexDefinition,
}

fn error(message: impl Into<String>) -> DescriptorError {
    DescriptorError(message.into())
}

fn nonempty(value: &str) -> bool {
    !value.trim().is_empty()
}

impl<'a> MetalComplex<'a> {
    pub fn new(
        molecule: &'a Molecule,
        definition: &'a ComplexDefinition,
    ) -> Result<Self, DescriptorError> {
        let d = definition;
        if ![
            &d.identity,
            &d.electronic_state_provenance,
            &d.coordination_geometry,
            &d.provenance,
        ]
        .iter()
        .all(|s| nonempty(s))
            || d.multiplicity == 0
        {
            return Err(error(
                "identity, explicit electronic state, geometry and provenance are required",
            ));
        }
        let metal = molecule
            .atoms
            .get(d.metal_index)
            .ok_or_else(|| error("metal index out of bounds"))?;
        const METALS: &[&str] = &[
            "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Y", "Zr", "Nb", "Mo", "Tc",
            "Ru", "Rh", "Pd", "Ag", "Cd", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg",
        ];
        if metal.element != d.metal_element || !METALS.contains(&d.metal_element.as_str()) {
            return Err(error(
                "explicit metal element disagrees with geometry or is unsupported",
            ));
        }
        if molecule
            .atoms
            .iter()
            .any(|a| !a.position.is_finite() || !a.vdw_radius.is_finite() || a.vdw_radius <= 0.0)
        {
            return Err(error("nonfinite geometry or invalid atom radius"));
        }
        let mut assigned = BTreeSet::from([d.metal_index]);
        const ELEMENTS: &str = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og";
        let mut electrons = -i64::from(d.formal_charge);
        for atom in &molecule.atoms {
            electrons += ELEMENTS
                .split_whitespace()
                .position(|s| s == atom.element)
                .map(|i| i as i64 + 1)
                .ok_or_else(|| error("unknown element in electronic-state declaration"))?;
        }
        let spin = i64::from(d.multiplicity) - 1;
        if electrons < spin || (electrons - spin) % 2 != 0 {
            return Err(error(
                "charge, electron count and multiplicity are inconsistent",
            ));
        }
        let mut instances = BTreeSet::new();
        if d.ligands.is_empty() {
            return Err(error("at least one explicitly mapped ligand is required"));
        }
        for ligand in &d.ligands {
            if !nonempty(&ligand.identity)
                || !nonempty(&ligand.instance)
                || !instances.insert(&ligand.instance)
                || ligand.atom_indices.is_empty()
                || ligand.donor_indices.is_empty()
            {
                return Err(error(
                    "ligands need identities, unique instances, atoms and explicit donors",
                ));
            }
            for &i in &ligand.atom_indices {
                if i >= molecule.atoms.len() || !assigned.insert(i) {
                    return Err(error(
                        "ligand atom partition overlaps, contains metal, or is out of bounds",
                    ));
                }
            }
            let mut donors = BTreeSet::new();
            for &i in &ligand.donor_indices {
                if !ligand.atom_indices.contains(&i) || !donors.insert(i) {
                    return Err(error(
                        "donors must be distinct mapped atoms of their ligand",
                    ));
                }
                if molecule.atoms[i].position == metal.position {
                    return Err(error("donor coincides with metal"));
                }
            }
        }
        if assigned.len() != molecule.atoms.len() {
            return Err(error(
                "every nonmetal atom must belong to one explicit ligand instance",
            ));
        }
        Ok(Self {
            molecule,
            definition,
        })
    }

    pub fn geometry(&self) -> CoordinationGeometry {
        let center = self.molecule.atoms[self.definition.metal_index]
            .position
            .as_dvec3();
        let distances: Vec<_> = self
            .definition
            .ligands
            .iter()
            .flat_map(|l| {
                l.donor_indices.iter().map(|&i| DonorDistance {
                    donor_index: i,
                    ligand_instance: l.instance.clone(),
                    distance_angstrom: (self.molecule.atoms[i].position.as_dvec3() - center)
                        .length(),
                })
            })
            .collect();
        let mut angles = Vec::new();
        for (i, a) in distances.iter().enumerate() {
            for b in &distances[i + 1..] {
                let u =
                    (self.molecule.atoms[a.donor_index].position.as_dvec3() - center).normalize();
                let v =
                    (self.molecule.atoms[b.donor_index].position.as_dvec3() - center).normalize();
                angles.push(CoordinationAngle {
                    donors: [a.donor_index, b.donor_index],
                    degrees: u.dot(v).clamp(-1.0, 1.0).acos().to_degrees(),
                    is_bite_angle: a.ligand_instance == b.ligand_instance,
                });
            }
        }
        let mut sorted: Vec<_> = angles.iter().map(|a| a.degrees).collect();
        sorted.sort_by(f64::total_cmp);
        let square = (distances.len() == 4).then(|| {
            (sorted
                .iter()
                .zip([90.0, 90.0, 90.0, 90.0, 180.0, 180.0])
                .map(|(a, b)| (a - b).powi(2))
                .sum::<f64>()
                / 6.0)
                .sqrt()
        });
        let tetra = (distances.len() == 4).then(|| {
            (sorted
                .iter()
                .map(|a| (a - (-1.0_f64 / 3.0).acos().to_degrees()).powi(2))
                .sum::<f64>()
                / 6.0)
                .sqrt()
        });
        CoordinationGeometry {
            coordination_number: distances.len(),
            linear_deviation_degrees: (distances.len() == 2).then(|| (180.0 - sorted[0]).abs()),
            square_planar_angle_rms_degrees: square,
            tetrahedral_angle_rms_degrees: tetra,
            distances,
            angles,
        }
    }

    pub fn select(&self, policy: &AtomSelection) -> Result<Vec<usize>, DescriptorError> {
        let mut selected = BTreeSet::new();
        match policy {
            AtomSelection::Explicit { include, exclude } => {
                let mut excluded = BTreeSet::new();
                for &i in include {
                    if i >= self.molecule.atoms.len()
                        || i == self.definition.metal_index
                        || !selected.insert(i)
                    {
                        return Err(error(
                            "inclusion contains central metal, duplicate or invalid atom",
                        ));
                    }
                }
                for &i in exclude {
                    if !selected.contains(&i) || !excluded.insert(i) {
                        return Err(error(
                            "exclusions must be distinct members of the explicit inclusion",
                        ));
                    }
                }
                selected.retain(|i| !excluded.contains(i));
            }
            AtomSelection::Ligands { instances } => {
                let mut seen = BTreeSet::new();
                for instance in instances {
                    let ligand = self
                        .definition
                        .ligands
                        .iter()
                        .find(|l| &l.instance == instance)
                        .ok_or_else(|| error("unknown ligand instance"))?;
                    if !seen.insert(instance) {
                        return Err(error("duplicate ligand instance"));
                    }
                    selected.extend(ligand.atom_indices.iter().copied());
                }
            }
            _ => {
                for l in &self.definition.ligands {
                    if matches!(policy, AtomSelection::AllNonMetal)
                        || matches!(policy, AtomSelection::AllInvestigated)
                            && l.role == LigandRole::Investigated
                        || matches!(policy, AtomSelection::Ancillary)
                            && l.role == LigandRole::Ancillary
                    {
                        selected.extend(l.atom_indices.iter().copied());
                    }
                }
            }
        }
        Ok(selected.into_iter().collect())
    }

    /// Reuse atom selection for finite-grid, certified, radial and Sterimol APIs.
    pub fn prepare(
        &self,
        policy: &AtomSelection,
        frame: &MetalFrame,
    ) -> Result<SelectedComplex, DescriptorError> {
        if !self
            .definition
            .ligands
            .iter()
            .any(|l| l.donor_indices.contains(&frame.donor_index))
        {
            return Err(error(
                "frame donor is not an explicitly declared coordinating atom",
            ));
        }
        if frame.plane_index == self.definition.metal_index {
            return Err(error("metal cannot define the donor plane"));
        }
        let center = self.molecule.atoms[self.definition.metal_index].position;
        let indices = self.select(policy)?;
        let selected = Molecule {
            atoms: indices
                .iter()
                .map(|&i| self.molecule.atoms[i].clone())
                .collect(),
        };
        // The established frame validation and arithmetic are used once. Its full
        // atom list is reduced by original index, so the metal never contributes.
        let mut prepared = BuriedVolumeCalculator::prepare_certified_frame(
            self.molecule,
            frame.donor_index,
            frame.plane_index,
            center,
            1.0,
            true,
        )?;
        prepared.atoms = indices.iter().map(|&i| prepared.atoms[i]).collect();
        Ok(SelectedComplex {
            identity: self.definition.identity.clone(),
            atom_indices: indices,
            molecule: selected,
            frame_molecule: self.molecule.clone(),
            frame: frame.clone(),
            center,
            axes: prepared.axes,
            unscaled_spheres: prepared.atoms,
        })
    }
}

/// Prepared, explicit occupancy selection. Central-metal occupancy is impossible.
pub struct SelectedComplex {
    identity: String,
    atom_indices: Vec<usize>,
    molecule: Molecule,
    frame_molecule: Molecule,
    frame: MetalFrame,
    center: Vec3,
    axes: [[f32; 3]; 3],
    unscaled_spheres: Vec<AtomicSphere>,
}

impl SelectedComplex {
    pub fn identity(&self) -> &str {
        &self.identity
    }
    pub fn atom_indices(&self) -> &[usize] {
        &self.atom_indices
    }
    pub fn axes(&self) -> [[f32; 3]; 3] {
        self.axes
    }
    pub fn finite_grid(
        &self,
        config: BuriedVolumeConfig,
    ) -> Result<RegionalBuriedVolume, DescriptorError> {
        BuriedVolumeCalculator::compute_explicit_frame(
            &self.frame_molecule,
            &self.molecule,
            self.frame.donor_index,
            self.frame.plane_index,
            self.center,
            config,
        )
        .map_err(|e| error(e.to_string()))
    }

    fn spheres(
        &self,
        radii_scale: f64,
        include_hydrogens: bool,
    ) -> Result<Vec<AtomicSphere>, DescriptorError> {
        if !radii_scale.is_finite() || radii_scale <= 0.0 {
            return Err(error("radii scale must be positive and finite"));
        }
        Ok(self
            .unscaled_spheres
            .iter()
            .zip(&self.molecule.atoms)
            .filter(|(_, a)| include_hydrogens || !a.element.eq_ignore_ascii_case("H"))
            .map(|(s, _)| AtomicSphere {
                center: s.center,
                radius: s.radius * radii_scale,
            })
            .collect())
    }

    pub fn certified_regions(
        &self,
        radius: f64,
        radii_scale: f64,
        include_hydrogens: bool,
        options: CertifiedVolumeOptions,
    ) -> Result<CertifiedRegionalVolumeResult, DescriptorError> {
        sphere_union_volume_certified_regions(
            AtomicSphere {
                center: [0.0; 3],
                radius,
            },
            &self.spheres(radii_scale, include_hydrogens)?,
            options,
        )
    }

    pub fn radius_profile(
        &self,
        radii: &[f64],
        radii_scale: f64,
        include_hydrogens: bool,
        options: CertifiedVolumeOptions,
    ) -> Result<CertifiedRadiusProfile, DescriptorError> {
        sphere_union_volume_certified_radius_profile(
            [0.0; 3],
            &self.spheres(radii_scale, include_hydrogens)?,
            radii,
            options,
        )
    }

    /// Raw geometric L from the actual metal origin, without historical +0.40 Å.
    /// Available only when the axis donor belongs to the selected occupancy atoms.
    pub fn sterimol(&self) -> Result<SterimolParams, DescriptorError> {
        let donor = self
            .atom_indices
            .iter()
            .position(|&i| i == self.frame.donor_index)
            .ok_or_else(|| error("Sterimol axis donor is absent from selection"))?;
        SterimolCalculator::compute_with_dummy(&self.molecule, donor, self.center)
    }
}

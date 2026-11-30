use super::{Molecule, covalent_radius};
use glam::Vec3;
use std::cell::RefCell;
use std::collections::VecDeque;
use std::error::Error;
use std::f32::consts::PI;
use std::fmt::{Display, Formatter};
use std::rc::Rc;

/// Geometric settings for a metal-centred buried-volume scan.
#[derive(Clone, Copy, Debug, PartialEq, serde::Serialize, serde::Deserialize)]
pub struct BuriedVolumeConfig {
    /// Radius of the integration sphere in ångströms.
    pub sphere_radius: f32,
    /// Volume represented by one grid point in Å³.
    pub density: f32,
    /// Distance from the donor atom to the virtual metal centre in ångströms.
    pub center_distance: f32,
    /// Scale applied to Bondi-style atomic radii.
    pub radii_scale: f32,
    /// Whether hydrogen atoms contribute to occupied volume.
    pub include_hydrogens: bool,
}

impl Default for BuriedVolumeConfig {
    fn default() -> Self {
        Self {
            sphere_radius: 3.5,
            density: 0.01,
            center_distance: 2.1,
            radii_scale: 1.17,
            include_hydrogens: false,
        }
    }
}

/// Buried-volume descriptors for one conformer.
#[derive(Clone, Copy, Debug, Default, PartialEq, serde::Serialize)]
pub struct BuriedVolumeParams {
    /// Mean ligand-occupied volume over the three donor-plane grids in Å³.
    pub buried_volume: f32,
    /// Occupied fraction of the integration sphere in percent.
    pub percent_buried_volume: f32,
    /// Smallest quadrant occupied volume across all donor-substituent orientations.
    pub qvbur_min: f32,
    /// Largest quadrant occupied volume across all donor-substituent orientations.
    pub qvbur_max: f32,
    /// Largest difference between adjacent quadrant occupied volumes.
    pub max_delta_qvbur: f32,
    /// Smallest octant occupied volume across all orientations.
    pub ovbur_min: f32,
    /// Largest octant occupied volume across all orientations.
    pub ovbur_max: f32,
    /// Mean occupied volume in the donor-facing hemisphere over three planes.
    pub near_vbur: f32,
    /// Mean occupied volume in the distal hemisphere over three planes.
    pub far_vbur: f32,
}

/// One explicitly oriented finite-grid volume estimate. Volumes are in Å³.
/// Quadrants are (++), (-+), (--), (+-) in the local XY plane. Octants use
/// the same order at z >= 0 followed by z < 0. Zero belongs to the positive side.
/// Each region is normalized by its own sampled point count, so regional sums
/// need not equal the separately normalized total on an odd grid.
#[derive(Clone, Debug, PartialEq, serde::Serialize)]
pub struct RegionalBuriedVolume {
    pub plane_atom_index: usize,
    /// Local X, Y, Z unit vectors, expressed in the source coordinate system.
    /// Negative Z faces the donor from the evaluation center.
    pub axes: [[f32; 3]; 3],
    pub buried_volume: f32,
    pub quadrants: [f32; 4],
    pub octants: [f32; 8],
    pub near_vbur: f32,
    pub far_vbur: f32,
}

/// The unchanged native summary plus all three source-identified plane estimates.
#[derive(Clone, Debug, PartialEq, serde::Serialize)]
pub struct BuriedVolumeDetails {
    pub summary: BuriedVolumeParams,
    /// Evaluation center in source coordinates (Å).
    pub center: [f32; 3],
    pub orientations: Vec<RegionalBuriedVolume>,
}

/// Explicit local spheres prepared with the established molecular frame.
/// Certificates refer to these represented local binary64 balls, not an exact
/// rotation of uncertain source coordinates. Frame coordinates use the legacy
/// f32 subtraction/dot convention; radii use the explicit continuous f64 scaling.
#[derive(Clone, Debug, serde::Serialize)]
pub struct CertifiedBuriedVolumeFrame {
    pub center: [f32; 3],
    pub axes: [[f32; 3]; 3],
    pub donor_atom_index: usize,
    pub plane_atom_index: usize,
    pub radii_scale: f64,
    pub include_hydrogens: bool,
    pub atoms: Vec<super::AtomicSphere>,
}

impl CertifiedBuriedVolumeFrame {
    /// Reuse this exact frame/center/atomic geometry over a radius profile.
    pub fn compute_radius_profile(
        &self,
        radii: &[f64],
        options: super::CertifiedVolumeOptions,
    ) -> Result<super::CertifiedRadiusProfile, super::DescriptorError> {
        super::sphere_union_volume_certified_radius_profile([0.0; 3], &self.atoms, radii, options)
    }

    /// Integrate all local regions. The evaluation sphere is centered at local zero.
    pub fn compute_regions(
        &self,
        radius: f64,
        options: super::CertifiedVolumeOptions,
    ) -> Result<super::CertifiedRegionalVolumeResult, super::DescriptorError> {
        super::sphere_union_volume_certified_regions(
            super::AtomicSphere {
                center: [0.0; 3],
                radius,
            },
            &self.atoms,
            options,
        )
    }
}

impl BuriedVolumeCalculator {
    /// One explicit frame with independently selected occupancy atoms.
    ///
    /// Frame indices refer to `frame_molecule`, while only `occupancy_molecule`
    /// contributes atom balls. This opt-in interface does not infer coordination,
    /// require a trivalent donor, or change the historical three-plane average.
    pub fn compute_explicit_frame(
        frame_molecule: &Molecule,
        occupancy_molecule: &Molecule,
        donor_idx: usize,
        plane_idx: usize,
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<RegionalBuriedVolume, BuriedVolumeError> {
        validate_config(config)?;
        if donor_idx == plane_idx
            || donor_idx >= frame_molecule.atoms.len()
            || plane_idx >= frame_molecule.atoms.len()
        {
            return Err(BuriedVolumeError(
                "donor and plane atoms must be valid and distinct".into(),
            ));
        }
        let basis = coordinate_basis(frame_molecule, donor_idx, plane_idx, center)?;
        let sphere = reusable_integration_grid(config);
        if sphere.is_empty() {
            return Err(BuriedVolumeError(
                "integration grid contains no points".into(),
            ));
        }
        let atoms = aligned_atoms(occupancy_molecule, center, basis, config)?;
        let volumes = occupied_grid_volumes(&sphere, &atoms, config.sphere_radius);
        Ok(RegionalBuriedVolume {
            plane_atom_index: plane_idx,
            axes: [basis.x.to_array(), basis.y.to_array(), basis.z.to_array()],
            buried_volume: volumes.buried_volume,
            quadrants: volumes.quadrants,
            octants: volumes.octants,
            near_vbur: volumes.near_vbur,
            far_vbur: volumes.far_vbur,
        })
    }

    /// Prepare one explicit donor-plane frame, independently of finite-grid density.
    /// The center and plane atom are supplied, so no coordination/protonation or
    /// ensemble population is inferred. Repeat for each desired molecular plane.
    pub fn prepare_certified_frame(
        molecule: &Molecule,
        donor_idx: usize,
        plane_idx: usize,
        center: Vec3,
        radii_scale: f64,
        include_hydrogens: bool,
    ) -> Result<CertifiedBuriedVolumeFrame, super::DescriptorError> {
        if donor_idx >= molecule.atoms.len()
            || plane_idx >= molecule.atoms.len()
            || donor_idx == plane_idx
        {
            return Err(super::DescriptorError(
                "invalid donor/plane atom indices".into(),
            ));
        }
        if !radii_scale.is_finite() || radii_scale <= 0.0 {
            return Err(super::DescriptorError(
                "continuous radii scale must be finite and positive".into(),
            ));
        }
        let basis = coordinate_basis(molecule, donor_idx, plane_idx, center)
            .map_err(|e| super::DescriptorError(e.to_string()))?;
        let mut atoms = Vec::with_capacity(molecule.atoms.len());
        for a in &molecule.atoms {
            if !include_hydrogens && a.element.eq_ignore_ascii_case("H") {
                continue;
            }
            if !a.position.is_finite() || !a.vdw_radius.is_finite() || a.vdw_radius <= 0.0 {
                return Err(super::DescriptorError(
                    "atom has invalid coordinates or radius".into(),
                ));
            }
            let delta = a.position - center;
            let local = Vec3::new(delta.dot(basis.x), delta.dot(basis.y), delta.dot(basis.z));
            let radius = f64::from(a.vdw_radius) * radii_scale;
            if !local.is_finite() || !radius.is_finite() || radius > 1e100 || radius == 0.0 {
                return Err(super::DescriptorError(
                    "aligned sphere exceeds continuous input domain".into(),
                ));
            }
            atoms.push(super::AtomicSphere {
                center: local.as_dvec3().to_array(),
                radius,
            });
        }
        Ok(CertifiedBuriedVolumeFrame {
            center: center.to_array(),
            axes: [basis.x.to_array(), basis.y.to_array(), basis.z.to_array()],
            donor_atom_index: donor_idx,
            plane_atom_index: plane_idx,
            radii_scale,
            include_hydrogens,
            atoms,
        })
    }
}

/// Conformer-ensemble aggregation used by Kraken-style descriptor tables.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct BuriedVolumeEnsembleParams {
    pub vbur_boltz: f32,
    pub vbur_min: f32,
    pub vbur_max: f32,
    pub vbur_delta: f32,
    pub qvbur_min_boltz: f32,
    pub qvbur_max_boltz: f32,
    pub max_delta_qvbur_boltz: f32,
    pub max_delta_qvbur_min: f32,
    pub max_delta_qvbur_max: f32,
    pub max_delta_qvbur_delta: f32,
    pub max_delta_qvbur_vburminconf: f32,
    pub near_vbur_boltz: f32,
    pub far_vbur_boltz: f32,
    pub conformer_count: usize,
}

/// Input or geometry failure in a buried-volume calculation.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct BuriedVolumeError(String);

impl Display for BuriedVolumeError {
    fn fmt(&self, formatter: &mut Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(&self.0)
    }
}

impl Error for BuriedVolumeError {}

/// Deterministic f32 voxel descriptors with an explicit geometric-center convention.
#[derive(Clone, Copy, Debug, Default)]
pub struct BuriedVolumeCalculator;

impl BuriedVolumeCalculator {
    /// Calculate one conformer's coordination-aware buried-volume descriptors.
    ///
    /// The virtual centre is placed 2.1 Å from the donor along a geometrically
    /// inferred lone-pair direction (negative sum of unit bond directions).
    /// This differs from both the raw-bond-vector DFT construction and an
    /// electronic localized-orbital center. The three covalently
    /// bonded donor substituents (see [`bonded_neighbors`], hydrogens
    /// included) are each used to define the XZ plane, matching Kraken's
    /// three-orientation quadrant scan.
    pub fn compute(
        molecule: &Molecule,
        donor_idx: usize,
        reference_neighbor_idx: usize,
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        crate::profile_scope!("buried_volume", "BuriedVolumeCalculator::compute");
        let (neighbor_indices, center) =
            donor_geometry(molecule, donor_idx, reference_neighbor_idx, config)?;
        Self::compute_from_center(molecule, donor_idx, neighbor_indices, center, config)
    }

    /// Check the same frame, input, and grid preconditions without calculating occupancy.
    pub fn validate_for_sterimol(
        molecule: &Molecule,
        donor_idx: usize,
        reference_neighbor_idx: usize,
        config: BuriedVolumeConfig,
    ) -> Result<(), BuriedVolumeError> {
        let (neighbors, center) =
            donor_geometry(molecule, donor_idx, reference_neighbor_idx, config)?;
        Self::validate_with_neighbors(molecule, donor_idx, neighbors, center, config)
    }

    /// Validate an explicitly supplied trivalent topology and coordination center.
    pub fn validate_with_neighbors(
        molecule: &Molecule,
        donor_idx: usize,
        neighbors: [usize; 3],
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<(), BuriedVolumeError> {
        validate_config(config)?;
        validate_neighbors(molecule, donor_idx, neighbors)?;
        if reusable_integration_grid(config).is_empty() {
            return Err(BuriedVolumeError(
                "integration grid contains no points".into(),
            ));
        }
        for plane in neighbors {
            let basis = coordinate_basis(molecule, donor_idx, plane, center)?;
            aligned_atoms(molecule, center, basis, config)?;
        }
        Ok(())
    }

    /// Calculate using three explicit bonded neighbors, without distance inference.
    /// Supplied topology is authoritative; neighbors must be distinct and valid.
    pub fn compute_with_neighbors(
        molecule: &Molecule,
        donor_idx: usize,
        neighbors: [usize; 3],
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        let center = coordination_center_with_neighbors(molecule, donor_idx, neighbors, config)?;
        Self::compute_from_center(molecule, donor_idx, neighbors, center, config)
    }

    /// Calculate using explicit bonded neighbors and an explicit coordination center.
    /// This also resolves an otherwise ambiguous planar-center sign.
    pub fn compute_with_center_and_neighbors(
        molecule: &Molecule,
        donor_idx: usize,
        neighbors: [usize; 3],
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        validate_config(config)?;
        validate_neighbors(molecule, donor_idx, neighbors)?;
        Self::compute_from_center(molecule, donor_idx, neighbors, center, config)
    }

    /// Calculate buried volume around an explicitly supplied coordination center.
    ///
    /// This path is used for xTB localized-molecular-orbital centers and avoids
    /// the geometric lone-pair approximation in [`Self::compute`].
    pub fn compute_with_center(
        molecule: &Molecule,
        donor_idx: usize,
        reference_neighbor_idx: usize,
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        crate::profile_scope!(
            "buried_volume",
            "BuriedVolumeCalculator::compute_with_center"
        );
        validate_config(config)?;
        let donor = molecule.atoms.get(donor_idx).ok_or_else(|| {
            BuriedVolumeError(format!("donor index {donor_idx} is out of bounds"))
        })?;
        if !donor.position.is_finite() || !center.is_finite() {
            return Err(BuriedVolumeError(
                "donor or coordination-center coordinate is not finite".to_owned(),
            ));
        }
        if center == donor.position {
            return Err(BuriedVolumeError(
                "coordination center coincides with donor atom".to_owned(),
            ));
        }
        let neighbor_indices = donor_neighbor_indices(molecule, donor_idx, reference_neighbor_idx)?;
        Self::compute_from_center(molecule, donor_idx, neighbor_indices, center, config)
    }

    fn compute_from_center(
        molecule: &Molecule,
        donor_idx: usize,
        neighbor_indices: [usize; 3],
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        Self::compute_from_center_recording(
            molecule,
            donor_idx,
            neighbor_indices,
            center,
            config,
            None,
        )
    }

    /// Expose every regional estimate without changing the established summary
    /// arithmetic. Atom indices and axes identify each orientation explicitly.
    pub fn compute_detailed_with_center_and_neighbors(
        molecule: &Molecule,
        donor_idx: usize,
        neighbors: [usize; 3],
        center: Vec3,
        config: BuriedVolumeConfig,
    ) -> Result<BuriedVolumeDetails, BuriedVolumeError> {
        validate_config(config)?;
        validate_neighbors(molecule, donor_idx, neighbors)?;
        let mut orientations = Vec::with_capacity(3);
        let summary = Self::compute_from_center_recording(
            molecule,
            donor_idx,
            neighbors,
            center,
            config,
            Some(&mut orientations),
        )?;
        Ok(BuriedVolumeDetails {
            summary,
            center: center.to_array(),
            orientations,
        })
    }

    fn compute_from_center_recording(
        molecule: &Molecule,
        donor_idx: usize,
        neighbor_indices: [usize; 3],
        center: Vec3,
        config: BuriedVolumeConfig,
        mut orientations: Option<&mut Vec<RegionalBuriedVolume>>,
    ) -> Result<BuriedVolumeParams, BuriedVolumeError> {
        crate::profile_scope!(
            "buried_volume",
            "BuriedVolumeCalculator::compute_from_center"
        );
        let sphere = reusable_integration_grid(config);
        if sphere.is_empty() {
            return Err(BuriedVolumeError(
                "integration grid contains no points".to_owned(),
            ));
        }

        let mut result = BuriedVolumeParams {
            qvbur_min: f32::INFINITY,
            ovbur_min: f32::INFINITY,
            ..BuriedVolumeParams::default()
        };
        let mut totals = [0.0_f32; 3];
        let mut near = [0.0_f32; 3];
        let mut far = [0.0_f32; 3];
        for (orientation_index, &plane_idx) in neighbor_indices.iter().enumerate() {
            let basis = coordinate_basis(molecule, donor_idx, plane_idx, center)?;
            let atoms = aligned_atoms(molecule, center, basis, config)?;
            let volumes = occupied_grid_volumes(&sphere, &atoms, config.sphere_radius);
            if let Some(regions) = orientations.as_mut() {
                regions.push(RegionalBuriedVolume {
                    plane_atom_index: plane_idx,
                    axes: [basis.x.to_array(), basis.y.to_array(), basis.z.to_array()],
                    buried_volume: volumes.buried_volume,
                    quadrants: volumes.quadrants,
                    octants: volumes.octants,
                    near_vbur: volumes.near_vbur,
                    far_vbur: volumes.far_vbur,
                });
            }
            totals[orientation_index] = volumes.buried_volume;
            near[orientation_index] = volumes.near_vbur;
            far[orientation_index] = volumes.far_vbur;
            result.qvbur_min = result
                .qvbur_min
                .min(volumes.quadrants.into_iter().fold(f32::INFINITY, f32::min));
            result.qvbur_max = result
                .qvbur_max
                .max(volumes.quadrants.into_iter().fold(0.0, f32::max));
            result.ovbur_min = result
                .ovbur_min
                .min(volumes.octants.into_iter().fold(f32::INFINITY, f32::min));
            result.ovbur_max = result
                .ovbur_max
                .max(volumes.octants.into_iter().fold(0.0, f32::max));
            let q = volumes.quadrants;
            let adjacent_delta = (0..4)
                .map(|index| (q[index] - q[(index + 3) % 4]).abs())
                .fold(0.0_f32, f32::max);
            result.max_delta_qvbur = result.max_delta_qvbur.max(adjacent_delta);
        }
        // The previous first-plane selection changed under atom permutations.
        // Average the same three lattice estimates symmetrically. Sorting before
        // reduction fixes f32 accumulation order without choosing a chemical axis.
        fn mean(mut values: [f32; 3]) -> f32 {
            values.sort_by(f32::total_cmp);
            values.into_iter().map(|value| value / 3.0).sum()
        }
        result.buried_volume = mean(totals);
        result.percent_buried_volume =
            100.0 * (result.buried_volume / sphere_volume(config.sphere_radius));
        result.near_vbur = mean(near);
        result.far_vbur = mean(far);
        Ok(result)
    }

    /// Aggregate conformer descriptors using normalized non-negative weights.
    pub fn aggregate(
        conformers: &[BuriedVolumeParams],
        weights: &[f32],
    ) -> Result<BuriedVolumeEnsembleParams, BuriedVolumeError> {
        crate::profile_scope!("conformer_processing", "BuriedVolumeCalculator::aggregate");
        if conformers.is_empty() || conformers.len() != weights.len() {
            return Err(BuriedVolumeError(
                "conformers and weights must have equal non-zero lengths".to_owned(),
            ));
        }
        if weights
            .iter()
            .any(|weight| !weight.is_finite() || *weight < 0.0)
        {
            return Err(BuriedVolumeError(
                "weights must be finite and non-negative".to_owned(),
            ));
        }
        if conformers.iter().any(|params| {
            [
                params.buried_volume,
                params.percent_buried_volume,
                params.qvbur_min,
                params.qvbur_max,
                params.max_delta_qvbur,
                params.ovbur_min,
                params.ovbur_max,
                params.near_vbur,
                params.far_vbur,
            ]
            .iter()
            .any(|value| !value.is_finite())
        }) {
            return Err(BuriedVolumeError(
                "conformer descriptors must be finite".to_owned(),
            ));
        }
        let scale = weights.iter().copied().fold(0.0_f32, f32::max);
        if scale == 0.0 {
            return Err(BuriedVolumeError(
                "conformer weights have zero total".to_owned(),
            ));
        }
        // Normalize before the sum can overflow, without an absolute epsilon
        // cutoff that would reject a valid common scaling of the weights.
        let scaled = weights
            .iter()
            .map(|weight| f64::from(*weight) / f64::from(scale))
            .collect::<Vec<_>>();
        let weight_sum = scaled.iter().sum::<f64>();
        let mean = |select: fn(&BuriedVolumeParams) -> f32| {
            (conformers
                .iter()
                .zip(&scaled)
                .map(|(params, weight)| f64::from(select(params)) * (weight / weight_sum))
                .sum::<f64>()) as f32
        };
        let mut ensemble = BuriedVolumeEnsembleParams {
            vbur_boltz: mean(|params| params.buried_volume),
            qvbur_min_boltz: mean(|params| params.qvbur_min),
            qvbur_max_boltz: mean(|params| params.qvbur_max),
            max_delta_qvbur_boltz: mean(|params| params.max_delta_qvbur),
            near_vbur_boltz: mean(|params| params.near_vbur),
            far_vbur_boltz: mean(|params| params.far_vbur),
            vbur_min: conformers[0].buried_volume,
            vbur_max: conformers[0].buried_volume,
            max_delta_qvbur_min: conformers[0].max_delta_qvbur,
            max_delta_qvbur_max: conformers[0].max_delta_qvbur,
            conformer_count: conformers.len(),
            ..BuriedVolumeEnsembleParams::default()
        };
        let mut minimum_vbur_index = 0;
        for (index, params) in conformers.iter().enumerate() {
            if params.buried_volume < conformers[minimum_vbur_index].buried_volume {
                minimum_vbur_index = index;
            }
            ensemble.vbur_min = ensemble.vbur_min.min(params.buried_volume);
            ensemble.vbur_max = ensemble.vbur_max.max(params.buried_volume);
            ensemble.max_delta_qvbur_min = ensemble.max_delta_qvbur_min.min(params.max_delta_qvbur);
            ensemble.max_delta_qvbur_max = ensemble.max_delta_qvbur_max.max(params.max_delta_qvbur);
        }
        ensemble.vbur_delta = ensemble.vbur_max - ensemble.vbur_min;
        ensemble.max_delta_qvbur_delta =
            ensemble.max_delta_qvbur_max - ensemble.max_delta_qvbur_min;
        ensemble.max_delta_qvbur_vburminconf = conformers[minimum_vbur_index].max_delta_qvbur;
        if [
            ensemble.vbur_boltz,
            ensemble.qvbur_min_boltz,
            ensemble.qvbur_max_boltz,
            ensemble.max_delta_qvbur_boltz,
            ensemble.near_vbur_boltz,
            ensemble.far_vbur_boltz,
            ensemble.vbur_delta,
            ensemble.max_delta_qvbur_delta,
        ]
        .iter()
        .any(|value| !value.is_finite())
        {
            return Err(BuriedVolumeError(
                "ensemble aggregation exceeds the finite f32 descriptor range".to_owned(),
            ));
        }
        Ok(ensemble)
    }
}

/// The virtual coordination centre for a donor: the point a fixed distance from
/// the donor along its geometrically inferred lone-pair direction, where a
/// coordinating metal (or a Sterimol dummy) sits.
///
/// This is the same centre [`BuriedVolumeCalculator::compute`] integrates
/// around, exposed so callers can place a metal probe or Sterimol dummy there.
pub fn coordination_center(
    molecule: &Molecule,
    donor_idx: usize,
    reference_neighbor_idx: usize,
    config: BuriedVolumeConfig,
) -> Result<Vec3, BuriedVolumeError> {
    crate::profile_scope!("donor_bond_detection", "coordination_center");
    donor_geometry(molecule, donor_idx, reference_neighbor_idx, config).map(|(_, center)| center)
}

/// Geometric coordination center using authoritative trivalent connectivity.
/// The negative sum of normalized bonds defines the direction. A planar
/// clearance tie has no unique sign and requires an explicit center instead.
pub fn coordination_center_with_neighbors(
    molecule: &Molecule,
    donor_idx: usize,
    neighbors: [usize; 3],
    config: BuriedVolumeConfig,
) -> Result<Vec3, BuriedVolumeError> {
    validate_config(config)?;
    validate_neighbors(molecule, donor_idx, neighbors)?;
    let donor = molecule.atoms[donor_idx].position;
    let direction = infer_lone_pair_direction(molecule, donor_idx, &neighbors)?;
    let center = donor + config.center_distance * direction;
    if !center.is_finite() || center == donor {
        return Err(BuriedVolumeError(
            "coordination center is non-finite or indistinguishable from donor at f32 precision"
                .into(),
        ));
    }
    Ok(center)
}

fn validate_neighbors(
    molecule: &Molecule,
    donor_idx: usize,
    neighbors: [usize; 3],
) -> Result<(), BuriedVolumeError> {
    let donor = molecule
        .atoms
        .get(donor_idx)
        .ok_or_else(|| BuriedVolumeError("donor index is out of bounds".into()))?;
    if !donor.position.is_finite() {
        return Err(BuriedVolumeError("donor coordinate is not finite".into()));
    }
    if neighbors[0] == neighbors[1] || neighbors[0] == neighbors[2] || neighbors[1] == neighbors[2]
    {
        return Err(BuriedVolumeError("donor neighbors must be distinct".into()));
    }
    for index in neighbors {
        let atom = molecule
            .atoms
            .get(index)
            .ok_or_else(|| BuriedVolumeError("neighbor index is out of bounds".into()))?;
        if index == donor_idx || !atom.position.is_finite() || atom.position == donor.position {
            return Err(BuriedVolumeError(
                "invalid or coincident donor neighbor".into(),
            ));
        }
    }
    Ok(())
}

/// Shared preconditions in the same order as the full buried-volume calculation.
fn donor_geometry(
    molecule: &Molecule,
    donor_idx: usize,
    reference_neighbor_idx: usize,
    config: BuriedVolumeConfig,
) -> Result<([usize; 3], Vec3), BuriedVolumeError> {
    validate_config(config)?;
    let donor = molecule
        .atoms
        .get(donor_idx)
        .ok_or_else(|| BuriedVolumeError(format!("donor index {donor_idx} is out of bounds")))?;
    if !donor.position.is_finite() {
        return Err(BuriedVolumeError(
            "donor coordinate is not finite".to_owned(),
        ));
    }
    let neighbor_indices = donor_neighbor_indices(molecule, donor_idx, reference_neighbor_idx)?;
    let center = coordination_center_with_neighbors(molecule, donor_idx, neighbor_indices, config)?;
    Ok((neighbor_indices, center))
}

#[derive(Clone, Copy)]
struct Basis {
    x: Vec3,
    y: Vec3,
    z: Vec3,
}

#[derive(Clone, Copy)]
struct AlignedAtom {
    position: Vec3,
    radius_squared: f32,
}

struct OccupiedVolumes {
    buried_volume: f32,
    quadrants: [f32; 4],
    octants: [f32; 8],
    near_vbur: f32,
    far_vbur: f32,
}

fn validate_config(config: BuriedVolumeConfig) -> Result<(), BuriedVolumeError> {
    if !config.sphere_radius.is_finite() || config.sphere_radius <= 0.0 {
        return Err(BuriedVolumeError(
            "sphere radius must be positive and finite".to_owned(),
        ));
    }
    if !config.density.is_finite() || config.density <= 0.0 {
        return Err(BuriedVolumeError(
            "density must be positive and finite".to_owned(),
        ));
    }
    if !config.center_distance.is_finite() || config.center_distance <= 0.0 {
        return Err(BuriedVolumeError(
            "centre distance must be positive and finite".to_owned(),
        ));
    }
    if !config.radii_scale.is_finite() || config.radii_scale <= 0.0 {
        return Err(BuriedVolumeError(
            "radii scale must be positive and finite".to_owned(),
        ));
    }
    let volume = sphere_volume(config.sphere_radius);
    let side = (volume / config.density * 6.0 / PI).cbrt().round().max(2.0);
    let max_points = (isize::MAX as usize) / std::mem::size_of::<Vec3>();
    if !volume.is_finite()
        || volume <= 0.0
        || !side.is_finite()
        || side > (max_points as f64).cbrt() as f32
        || !(config.sphere_radius * config.sphere_radius).is_finite()
    {
        return Err(BuriedVolumeError(
            "integration grid exceeds finite representable range".into(),
        ));
    }

    Ok(())
}

/// Tolerance applied to summed covalent radii when inferring bonds from
/// Cartesian coordinates. This heuristic can include non-bonded close contacts;
/// supplied connectivity should be used when available.
const BOND_TOLERANCE_FACTOR: f32 = 1.3;

/// Covalently bonded neighbours of `donor_idx` as `(distance_squared, index)`,
/// sorted by ascending distance then index.
///
/// The bond cutoff is `BOND_TOLERANCE_FACTOR` × the summed covalent radii.
/// `donor_idx` must be a valid atom index. This is the single source of the
/// covalent-radius frame used by both the buried-volume quadrant frame and the
/// `descriptors` command's donor detection, so the two never drift apart.
pub fn bonded_neighbors(molecule: &Molecule, donor_idx: usize) -> Vec<(f32, usize)> {
    crate::profile_scope!("donor_bond_detection", "bonded_neighbors");
    let donor = &molecule.atoms[donor_idx];
    let donor_covalent = covalent_radius(&donor.element);
    let mut bonded = molecule
        .atoms
        .iter()
        .enumerate()
        .filter(|(index, _)| *index != donor_idx)
        .filter_map(|(index, atom)| {
            let distance_squared = atom.position.distance_squared(donor.position);
            let bond_cutoff =
                BOND_TOLERANCE_FACTOR * (donor_covalent + covalent_radius(&atom.element));
            (distance_squared <= bond_cutoff * bond_cutoff).then_some((distance_squared, index))
        })
        .collect::<Vec<_>>();
    bonded.sort_by(|left, right| {
        left.0
            .total_cmp(&right.0)
            .then_with(|| left.1.cmp(&right.1))
    });
    bonded
}

/// Identify the three atoms covalently bonded to a trivalent donor.
///
/// Substituents are selected by covalent-radius bond detection, **including any
/// bonded hydrogens**, rather than by taking the three nearest heavy atoms.
/// The nearest-heavy heuristic silently misidentifies the frame of primary and
/// secondary phosphines (R–PH2, R2P–H): it discards the bonded hydrogens and
/// reaches for distant non-bonded heavy atoms, which places the lone-pair
/// centre in empty space (spurious `max_delta_qvbur = 0`) or skews it (gross
/// overestimates). Distance inference itself can still include close non-bonded
/// contacts; explicit-neighbor APIs avoid that ambiguity.
///
/// Hydrogens participate only in defining the geometric frame here; whether
/// they contribute occupied volume remains governed by [`BuriedVolumeConfig`].
fn donor_neighbor_indices(
    molecule: &Molecule,
    donor_idx: usize,
    reference_neighbor_idx: usize,
) -> Result<[usize; 3], BuriedVolumeError> {
    crate::profile_scope!("donor_bond_detection", "donor_neighbor_indices");
    if reference_neighbor_idx == donor_idx || reference_neighbor_idx >= molecule.atoms.len() {
        return Err(BuriedVolumeError(
            "reference neighbor index is invalid".to_owned(),
        ));
    }
    // `bonded_neighbors` returns the covalent-radius frame already sorted by
    // ascending distance then index.
    let bonded = bonded_neighbors(molecule, donor_idx);
    if bonded.len() != 3 {
        return Err(BuriedVolumeError(format!(
            "donor must be trivalent for the quadrant frame, found {} bonded substituents",
            bonded.len()
        )));
    }
    if !bonded
        .iter()
        .any(|(_, index)| *index == reference_neighbor_idx)
    {
        return Err(BuriedVolumeError(
            "reference neighbor is not bonded to the donor".to_owned(),
        ));
    }
    // Deterministic order: reference substituent first, then the remaining two
    // by ascending distance and index. Order does not affect the min/max
    // quadrant descriptors, but keeps the audit output reproducible.
    let mut neighbors = [reference_neighbor_idx; 3];
    let mut cursor = 1;
    for (_, index) in bonded {
        if index != reference_neighbor_idx {
            neighbors[cursor] = index;
            cursor += 1;
        }
    }
    Ok(neighbors)
}

fn infer_lone_pair_direction(
    molecule: &Molecule,
    donor_idx: usize,
    neighbors: &[usize; 3],
) -> Result<Vec3, BuriedVolumeError> {
    crate::profile_scope!("donor_bond_detection", "infer_lone_pair_direction");
    let donor = molecule.atoms[donor_idx].position;
    let mut vectors = neighbors.map(|index| {
        let displacement = molecule.atoms[index].position - donor;
        let squared = displacement.length_squared();
        if squared.is_finite() && squared > f32::EPSILON {
            displacement.normalize()
        } else {
            // Only the demonstrated small/overflow-prone normalization path
            // needs wider intermediates; ordinary donor arithmetic stays f32.
            (molecule.atoms[index].position.as_dvec3() - donor.as_dvec3())
                .normalize()
                .as_vec3()
        }
    });
    // Reproducible sum and planar reference under neighbor/atom permutations.
    vectors.sort_by(|a, b| {
        a.x.total_cmp(&b.x)
            .then(a.y.total_cmp(&b.y))
            .then(a.z.total_cmp(&b.z))
    });
    if vectors.iter().any(|vector| !vector.is_finite()) {
        return Err(BuriedVolumeError(
            "donor and substituent coordinates are coincident".to_owned(),
        ));
    }
    let opposing_sum = -(vectors[0] + vectors[1] + vectors[2]);
    if opposing_sum.length_squared() > 1.0e-4 {
        return Ok(opposing_sum.normalize());
    }

    let normal = vectors[0].cross(vectors[1]);
    if normal.length_squared() <= 1.0e-6 {
        return Err(BuriedVolumeError(
            "donor substituents do not define a lone-pair direction".to_owned(),
        ));
    }
    let candidate = normal.normalize();
    // In the planar fallback, an exact f32 equality comparison can select a
    // sign solely because a rigid transform rounded the input coordinates or
    // because adding a unit probe to a translated donor lost precision.
    // Resolve the fixed represented trial normal only when coordinate-rounding
    // clearance intervals are disjoint. This does not propagate uncertainty in
    // the inferred normal itself or establish an experimental coordinate error.
    let positive = center_clearance_interval(molecule, donor_idx, candidate)?;
    let negative = center_clearance_interval(molecule, donor_idx, -candidate)?;
    if positive.0 > negative.1 {
        Ok(candidate)
    } else if negative.0 > positive.1 {
        Ok(-candidate)
    } else {
        Err(BuriedVolumeError(
            "planar coordination direction is ambiguous at input coordinate precision; supply an explicit center".into(),
        ))
    }
}

/// Half the larger adjacent f32 spacing: a conservative symmetric rounding cell.
fn coordinate_halfwidth(value: f32) -> f64 {
    let magnitude = value.abs();
    let bits = magnitude.to_bits();
    let gap = if bits == f32::MAX.to_bits() {
        f64::from(magnitude) - f64::from(f32::from_bits(bits - 1))
    } else {
        f64::from(f32::from_bits(bits + 1)) - f64::from(magnitude)
    };
    gap * 0.5
}

// Explicit adjacent-value operations preserve the crate's Rust 1.85 support.
fn outward_down(value: f64) -> f64 {
    if value == 0.0 {
        return -f64::from_bits(1);
    }
    f64::from_bits(if value > 0.0 {
        value.to_bits() - 1
    } else {
        value.to_bits() + 1
    })
}

fn outward_up(value: f64) -> f64 {
    if value == 0.0 {
        return f64::from_bits(1);
    }
    f64::from_bits(if value > 0.0 {
        value.to_bits() + 1
    } else {
        value.to_bits() - 1
    })
}

/// Squared nearest-heavy-atom distance intervals for a fixed one-Å trial normal.
/// Only coordinate rounding is propagated; the represented probe stays fixed.
fn center_clearance_interval(
    molecule: &Molecule,
    donor_idx: usize,
    probe: Vec3,
) -> Result<(f64, f64), BuriedVolumeError> {
    crate::profile_scope!("donor_bond_detection", "center_clearance");
    let donor = molecule.atoms[donor_idx].position.to_array();
    let mut nearest = (f64::INFINITY, f64::INFINITY);
    for (index, atom) in molecule.atoms.iter().enumerate() {
        if index == donor_idx || atom.element.eq_ignore_ascii_case("H") {
            continue;
        }
        if !atom.position.is_finite() {
            return Err(BuriedVolumeError("atom coordinate is not finite".into()));
        }
        let mut distance = (0.0, 0.0);
        for ((a, d), p) in atom
            .position
            .to_array()
            .into_iter()
            .zip(donor)
            .zip(probe.to_array())
        {
            let da = coordinate_halfwidth(a);
            let dd = coordinate_halfwidth(d);
            let a = f64::from(a);
            let d = f64::from(d);
            let p = f64::from(p);
            let low = outward_down(outward_down(outward_down(a - da) - outward_up(d + dd)) - p);
            let high = outward_up(outward_up(outward_up(a + da) - outward_down(d - dd)) - p);
            let closest = if low <= 0.0 && high >= 0.0 {
                0.0
            } else {
                low.abs().min(high.abs())
            };
            let farthest = low.abs().max(high.abs());
            distance.0 =
                outward_down(distance.0 + outward_down(closest * closest).max(0.0)).max(0.0);
            distance.1 = outward_up(distance.1 + outward_up(farthest * farthest));
        }
        nearest.0 = nearest.0.min(distance.0);
        nearest.1 = nearest.1.min(distance.1);
    }
    Ok(nearest)
}

fn coordinate_basis(
    molecule: &Molecule,
    donor_idx: usize,
    plane_idx: usize,
    center: Vec3,
) -> Result<Basis, BuriedVolumeError> {
    crate::profile_scope!("buried_volume", "buried_volume::coordinate_basis");
    // Morfeus maps the centre->donor vector onto negative Z.
    if !center.is_finite() || center == molecule.atoms[donor_idx].position {
        return Err(BuriedVolumeError(
            "coordination center is invalid or coincident with donor".into(),
        ));
    }
    let z = -(molecule.atoms[donor_idx].position - center).normalize();
    let plane_vector = molecule.atoms[plane_idx].position - center;
    let x_projection = plane_vector - z * plane_vector.dot(z);
    if !z.is_finite() || !x_projection.is_finite() || x_projection.length_squared() <= 1.0e-8 {
        // Resolve a genuinely nonzero small plane rather than imposing the
        // old absolute threshold. A cross-product construction avoids subtracting
        // nearly equal axial projections in the audited nearly-collinear case.
        let axis = center.as_dvec3() - molecule.atoms[donor_idx].position.as_dvec3();
        let plane = molecule.atoms[plane_idx].position.as_dvec3() - center.as_dvec3();
        let normal = plane.cross(axis);
        if normal.length_squared() == 0.0 || !normal.is_finite() {
            return Err(BuriedVolumeError(
                "donor plane atom is collinear with the coordination axis".into(),
            ));
        }
        let z = axis.normalize();
        let y = normal.normalize();
        let x = z.cross(y);
        return Ok(Basis {
            x: x.as_vec3(),
            y: -y.as_vec3(),
            z: z.as_vec3(),
        });
    }
    let x = x_projection.normalize();
    let y = z.cross(x).normalize();
    Ok(Basis { x, y, z })
}

fn aligned_atoms(
    molecule: &Molecule,
    center: Vec3,
    basis: Basis,
    config: BuriedVolumeConfig,
) -> Result<Vec<AlignedAtom>, BuriedVolumeError> {
    crate::profile_scope!("buried_volume", "buried_volume::aligned_atoms");
    molecule
        .atoms
        .iter()
        .filter(|atom| config.include_hydrogens || !atom.element.eq_ignore_ascii_case("H"))
        .map(|atom| {
            if !atom.position.is_finite() || !atom.vdw_radius.is_finite() || atom.vdw_radius <= 0.0
            {
                return Err(BuriedVolumeError(
                    "atom has invalid coordinates or radius".to_owned(),
                ));
            }
            let relative = atom.position - center;
            let position = Vec3::new(
                relative.dot(basis.x),
                relative.dot(basis.y),
                relative.dot(basis.z),
            );
            let radius = atom.vdw_radius * config.radii_scale;
            let radius_squared = radius * radius;
            if !position.is_finite() || !radius_squared.is_finite() || radius_squared == 0.0 {
                return Err(BuriedVolumeError(
                    "aligned coordinate or squared radius exceeds finite f32 range".into(),
                ));
            }
            Ok(AlignedAtom {
                position,
                radius_squared,
            })
        })
        .collect()
}

fn integration_grid(config: BuriedVolumeConfig) -> Vec<Vec3> {
    crate::profile_scope!("buried_volume", "buried_volume::integration_grid");
    let volume = sphere_volume(config.sphere_radius);
    let side_points = ((volume / config.density * 6.0 / PI).cbrt().round() as usize).max(2);
    let step = 2.0 * config.sphere_radius / (side_points - 1) as f32;
    let radius_squared = config.sphere_radius * config.sphere_radius;
    let mut points = Vec::with_capacity(side_points.pow(3));
    for ix in 0..side_points {
        let x = -config.sphere_radius + ix as f32 * step;
        for iy in 0..side_points {
            let y = -config.sphere_radius + iy as f32 * step;
            for iz in 0..side_points {
                let z = -config.sphere_radius + iz as f32 * step;
                let point = Vec3::new(x, y, z);
                if point.length_squared() <= radius_squared {
                    points.push(point);
                }
            }
        }
    }
    points
}

// Radius and density are the only grid inputs. Exact bit keys preserve every
// original f32 node and boundary decision, including when callers change modes.
// A bounded LRU per worker avoids cross-thread contention and amortizes radius
// profiles. Oversized grids are returned without disturbing retained entries.
#[derive(Clone, Debug, PartialEq)]
struct GridBlock {
    x: f32,
    y: f32,
    start: usize,
    len: usize,
    positive: u64,
    quadrant: usize,
}

#[derive(Clone, Debug, PartialEq)]
struct PreparedGrid {
    points: Vec<Vec3>,
    z: Vec<f32>,
    blocks: Vec<GridBlock>,
    quadrant_total: [usize; 4],
    octant_total: [usize; 8],
}

impl std::ops::Deref for PreparedGrid {
    type Target = Vec<Vec3>;
    fn deref(&self) -> &Self::Target {
        &self.points
    }
}

impl PreparedGrid {
    fn new(points: Vec<Vec3>) -> Self {
        let mut grid = Self {
            z: Vec::with_capacity(points.len()),
            blocks: Vec::new(),
            quadrant_total: [0; 4],
            octant_total: [0; 8],
            points,
        };
        for row in grid
            .points
            .chunk_by(|a, b| a.x.to_bits() == b.x.to_bits() && a.y.to_bits() == b.y.to_bits())
        {
            let quadrant = quadrant_index(row[0]);
            for block in row.chunks(64) {
                let start = grid.z.len();
                let mut positive = 0_u64;
                for (i, point) in block.iter().enumerate() {
                    grid.z.push(point.z);
                    positive |= u64::from(point.z >= 0.0) << i;
                }
                let positive_count = positive.count_ones() as usize;
                grid.quadrant_total[quadrant] += block.len();
                grid.octant_total[quadrant] += positive_count;
                grid.octant_total[quadrant + 4] += block.len() - positive_count;
                grid.blocks.push(GridBlock {
                    x: row[0].x,
                    y: row[0].y,
                    start,
                    len: block.len(),
                    positive,
                    quadrant,
                });
            }
        }
        grid
    }

    fn retained_bytes(&self) -> usize {
        self.points.capacity() * std::mem::size_of::<Vec3>()
            + self.z.capacity() * std::mem::size_of::<f32>()
            + self.blocks.capacity() * std::mem::size_of::<GridBlock>()
    }
}

type GridCacheEntry = ((u32, u32), Rc<PreparedGrid>);
thread_local! {
    static GRID_CACHE: RefCell<VecDeque<GridCacheEntry>> = const { RefCell::new(VecDeque::new()) };
}

fn reusable_integration_grid(config: BuriedVolumeConfig) -> Rc<PreparedGrid> {
    const MAX_CACHED_BYTES: usize = 8 * 1024 * 1024;
    const MAX_CACHED_ENTRIES: usize = 8;
    let key = (config.sphere_radius.to_bits(), config.density.to_bits());
    GRID_CACHE.with(|cache| {
        let mut cache = cache.borrow_mut();
        if let Some(index) = cache.iter().position(|(cached_key, _)| *cached_key == key) {
            let entry = cache.remove(index).unwrap();
            let grid = Rc::clone(&entry.1);
            cache.push_back(entry);
            return grid;
        }
        let grid = Rc::new(PreparedGrid::new(integration_grid(config)));
        let bytes = grid.retained_bytes();
        if bytes <= MAX_CACHED_BYTES {
            let mut retained = cache
                .iter()
                .map(|(_, grid)| grid.retained_bytes())
                .sum::<usize>();
            while retained + bytes > MAX_CACHED_BYTES || cache.len() >= MAX_CACHED_ENTRIES {
                let (_, previous) = cache.pop_front().unwrap();
                retained -= previous.retained_bytes();
            }
            cache.push_back((key, Rc::clone(&grid)));
        }
        grid
    })
}

fn occupied_grid_volumes(
    grid: &PreparedGrid,
    atoms: &[AlignedAtom],
    sphere_radius: f32,
) -> OccupiedVolumes {
    crate::profile_scope!("buried_volume", "buried_volume::occupied_volumes");
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    if std::is_x86_feature_detected!("avx2") && std::is_x86_feature_detected!("popcnt") {
        // SAFETY: checked features; metadata refers to ranges built from the
        // exact original point rows and does not depend on atomic geometry.
        return unsafe { occupied_prepared_avx2(grid, atoms, sphere_radius) };
    }
    occupied_volumes_scalar(&grid.points, atoms, sphere_radius)
}

#[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
#[target_feature(enable = "avx2,popcnt")]
unsafe fn occupied_prepared_avx2(
    grid: &PreparedGrid,
    atoms: &[AlignedAtom],
    sphere_radius: f32,
) -> OccupiedVolumes {
    let mut occupied_total = 0;
    let mut quadrant_occupied = [0; 4];
    let mut octant_occupied = [0; 8];
    for block in &grid.blocks {
        let z = &grid.z[block.start..block.start + block.len];
        let full = u64::MAX >> (64 - block.len);
        let mut occupied = 0_u64;
        for atom in atoms {
            let dx = block.x - atom.position.x;
            let dy = block.y - atom.position.y;
            let xy_squared = dx * dx + dy * dy;
            if xy_squared > atom.radius_squared {
                continue;
            }
            // SAFETY: target features and the bounded Z range are established.
            occupied |=
                unsafe { row_mask_avx2(z, atom.position.z, xy_squared, atom.radius_squared) };
            if occupied == full {
                break;
            }
        }
        let hits = occupied.count_ones() as usize;
        let positive_hits = (block.positive & occupied).count_ones() as usize;
        occupied_total += hits;
        quadrant_occupied[block.quadrant] += hits;
        octant_occupied[block.quadrant] += positive_hits;
        octant_occupied[block.quadrant + 4] += hits - positive_hits;
    }
    volumes_from_counts(
        grid.points.len(),
        sphere_radius,
        occupied_total,
        grid.quadrant_total,
        quadrant_occupied,
        grid.octant_total,
        octant_occupied,
    )
}

#[allow(dead_code)] // The source-bound research observer also exercises arbitrary point slices.
fn occupied_volumes(sphere: &[Vec3], atoms: &[AlignedAtom], sphere_radius: f32) -> OccupiedVolumes {
    crate::profile_scope!("buried_volume", "buried_volume::occupied_volumes");
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    if std::is_x86_feature_detected!("avx2") && std::is_x86_feature_detected!("popcnt") {
        // SAFETY: both target features are checked at runtime. The SIMD helper
        // loads only complete eight-element groups from a bounded stack slice.
        return unsafe { occupied_volumes_avx2(sphere, atoms, sphere_radius) };
    }
    occupied_volumes_scalar(sphere, atoms, sphere_radius)
}

fn occupied_volumes_scalar(
    sphere: &[Vec3],
    atoms: &[AlignedAtom],
    sphere_radius: f32,
) -> OccupiedVolumes {
    struct RowCandidate {
        z: f32,
        radius_squared: f32,
        xy_squared: f32,
    }

    let mut occupied_total = 0_usize;
    let mut quadrant_total = [0_usize; 4];
    let mut quadrant_occupied = [0_usize; 4];
    let mut octant_total = [0_usize; 8];
    let mut octant_occupied = [0_usize; 8];
    let mut row_xy = None;
    let mut next_atom = 0;
    let mut candidates: Vec<RowCandidate> = Vec::with_capacity(atoms.len().min(64));
    for point in sphere {
        let xy = (point.x.to_bits(), point.y.to_bits());
        if row_xy != Some(xy) {
            row_xy = Some(xy);
            next_atom = 0;
            candidates.clear();
        }
        let quadrant = quadrant_index(*point);
        let octant = octant_index(*point);
        quadrant_total[quadrant] += 1;
        octant_total[octant] += 1;
        // glam::Vec3 uses (dx*dx + dy*dy) + dz*dz. A row reuses the
        // bit-identical first sum without changing that f32 operation order.
        let mut occupied = candidates.iter().any(|candidate| {
            let dz = point.z - candidate.z;
            candidate.xy_squared + dz * dz <= candidate.radius_squared
        });
        // The cache covers retained atoms from [0, next_atom), in original
        // order. Extend it only after all cached candidates miss this point;
        // a dense first-atom hit therefore never prepares the unused suffix.
        while !occupied && next_atom < atoms.len() {
            let atom = &atoms[next_atom];
            next_atom += 1;
            let dx = point.x - atom.position.x;
            let dy = point.y - atom.position.y;
            let xy_squared = dx * dx + dy * dy;
            // Adding a non-negative z square cannot turn this miss into a hit.
            // A NaN comparison is false and retains the candidate; inf <= inf
            // behavior is preserved by the final test.
            if xy_squared > atom.radius_squared {
                continue;
            }
            candidates.push(RowCandidate {
                z: atom.position.z,
                radius_squared: atom.radius_squared,
                xy_squared,
            });
            let dz = point.z - atom.position.z;
            occupied = xy_squared + dz * dz <= atom.radius_squared;
        }
        if occupied {
            occupied_total += 1;
            quadrant_occupied[quadrant] += 1;
            octant_occupied[octant] += 1;
        }
    }
    volumes_from_counts(
        sphere.len(),
        sphere_radius,
        occupied_total,
        quadrant_total,
        quadrant_occupied,
        octant_total,
        octant_occupied,
    )
}

fn volumes_from_counts(
    point_count: usize,
    sphere_radius: f32,
    occupied_total: usize,
    quadrant_total: [usize; 4],
    quadrant_occupied: [usize; 4],
    octant_total: [usize; 8],
    octant_occupied: [usize; 8],
) -> OccupiedVolumes {
    let volume = sphere_volume(sphere_radius);
    let quadrants = std::array::from_fn(|index| {
        occupied_fraction(quadrant_occupied[index], quadrant_total[index]) * volume / 4.0
    });
    let octants = std::array::from_fn(|index| {
        occupied_fraction(octant_occupied[index], octant_total[index]) * volume / 8.0
    });
    let near_vbur = octants[4..].iter().sum();
    let far_vbur = octants[..4].iter().sum();
    OccupiedVolumes {
        buried_volume: occupied_fraction(occupied_total, point_count) * volume,
        quadrants,
        octants,
        near_vbur,
        far_vbur,
    }
}

#[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
#[target_feature(enable = "avx2,popcnt")]
unsafe fn occupied_volumes_avx2(
    sphere: &[Vec3],
    atoms: &[AlignedAtom],
    sphere_radius: f32,
) -> OccupiedVolumes {
    let mut occupied_total = 0;
    let mut quadrant_total = [0; 4];
    let mut quadrant_occupied = [0; 4];
    let mut octant_total = [0; 8];
    let mut octant_occupied = [0; 8];
    for row in
        sphere.chunk_by(|a, b| a.x.to_bits() == b.x.to_bits() && a.y.to_bits() == b.y.to_bits())
    {
        let quadrant = quadrant_index(row[0]);
        for block in row.chunks(64) {
            let mut z = [0.0_f32; 64];
            let mut positive = 0_u64;
            for (i, point) in block.iter().enumerate() {
                z[i] = point.z;
                positive |= u64::from(point.z >= 0.0) << i;
            }
            let z = &z[..block.len()];
            let full = u64::MAX >> (64 - block.len());
            let mut occupied = 0_u64;
            for atom in atoms {
                let dx = row[0].x - atom.position.x;
                let dy = row[0].y - atom.position.y;
                let xy_squared = dx * dx + dy * dy;
                if xy_squared > atom.radius_squared {
                    continue;
                }
                // SAFETY: this function has the helper's required AVX2 feature.
                occupied |=
                    unsafe { row_mask_avx2(z, atom.position.z, xy_squared, atom.radius_squared) };
                if occupied == full {
                    break;
                }
            }
            let hits = occupied.count_ones() as usize;
            let positive_count = positive.count_ones() as usize;
            let positive_hits = (positive & occupied).count_ones() as usize;
            occupied_total += hits;
            quadrant_total[quadrant] += block.len();
            quadrant_occupied[quadrant] += hits;
            octant_total[quadrant] += positive_count;
            octant_total[quadrant + 4] += block.len() - positive_count;
            octant_occupied[quadrant] += positive_hits;
            octant_occupied[quadrant + 4] += hits - positive_hits;
        }
    }
    volumes_from_counts(
        sphere.len(),
        sphere_radius,
        occupied_total,
        quadrant_total,
        quadrant_occupied,
        octant_total,
        octant_occupied,
    )
}

#[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
#[inline]
#[target_feature(enable = "avx2")]
unsafe fn row_mask_avx2(z: &[f32], center_z: f32, xy_squared: f32, radius_squared: f32) -> u64 {
    #[cfg(target_arch = "x86")]
    use std::arch::x86::*;
    #[cfg(target_arch = "x86_64")]
    use std::arch::x86_64::*;
    debug_assert!(z.len() <= 64);
    // SAFETY: AVX2 is a precondition of this function; every memory load is
    // guarded by its slice length. Older supported Rust versions also require
    // an unsafe block for these target-specific arithmetic intrinsics.
    unsafe {
        let center = _mm256_set1_ps(center_z);
        let xy = _mm256_set1_ps(xy_squared);
        let radius = _mm256_set1_ps(radius_squared);
        let mut mask = 0_u64;
        let mut i = 0;
        while i + 8 <= z.len() {
            // SAFETY: the loop condition proves all eight unaligned loads are in z.
            let positions = _mm256_loadu_ps(z.as_ptr().add(i));
            let dz = _mm256_sub_ps(positions, center);
            let distance = _mm256_add_ps(xy, _mm256_mul_ps(dz, dz));
            let occupied = _mm256_cmp_ps::<_CMP_LE_OQ>(distance, radius);
            mask |= (_mm256_movemask_ps(occupied) as u64) << i;
            i += 8;
        }
        if i < z.len() && z.len() >= 8 {
            // Re-evaluate the final eight points instead of assembling a scalar
            // tail. Overlapping lanes repeat identical operations; OR is
            // idempotent, so every bit (including boundary decisions) is kept.
            let start = z.len() - 8;
            let positions = _mm256_loadu_ps(z.as_ptr().add(start));
            let dz = _mm256_sub_ps(positions, center);
            let distance = _mm256_add_ps(xy, _mm256_mul_ps(dz, dz));
            let occupied = _mm256_cmp_ps::<_CMP_LE_OQ>(distance, radius);
            mask |= (_mm256_movemask_ps(occupied) as u64) << start;
            i = z.len();
        }
        for (offset, &position) in z[i..].iter().enumerate() {
            let dz = position - center_z;
            mask |= u64::from(xy_squared + dz * dz <= radius_squared) << (i + offset);
        }
        mask
    }
}

fn quadrant_index(point: Vec3) -> usize {
    match (point.x >= 0.0, point.y >= 0.0) {
        (true, true) => 0,
        (false, true) => 1,
        (false, false) => 2,
        (true, false) => 3,
    }
}

fn octant_index(point: Vec3) -> usize {
    let quadrant = quadrant_index(point);
    if point.z >= 0.0 {
        quadrant
    } else {
        4 + quadrant
    }
}

fn occupied_fraction(occupied: usize, total: usize) -> f32 {
    if total == 0 {
        0.0
    } else {
        occupied as f32 / total as f32
    }
}

fn sphere_volume(radius: f32) -> f32 {
    4.0 * PI * radius.powi(3) / 3.0
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::geometry::Atom;

    #[test]
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    fn prepared_rows_preserve_each_point_and_union_bit() {
        if !std::is_x86_feature_detected!("avx2") {
            return;
        }
        for (radius, density) in [(2.5, 0.08), (3.5, 0.01), (3.5, 0.0005)] {
            let grid = PreparedGrid::new(integration_grid(BuriedVolumeConfig {
                sphere_radius: radius,
                density,
                ..Default::default()
            }));
            let mut atoms = vec![
                AlignedAtom {
                    position: Vec3::ZERO,
                    radius_squared: 1.0,
                },
                AlignedAtom {
                    position: Vec3::new(1.0, -1.0, 0.5),
                    radius_squared: 2.0,
                },
                AlignedAtom {
                    position: Vec3::new(-1.0, 0.5, -1.0),
                    radius_squared: 0.25,
                },
            ];
            // Sphere radii equal to actual represented squared point distances
            // deliberately exercise inclusive boundaries in the original graph.
            for index in [0, grid.points.len() / 3, grid.points.len() - 1] {
                atoms.push(AlignedAtom {
                    position: Vec3::ZERO,
                    radius_squared: grid.points[index].length_squared(),
                });
            }
            let mut cursor = 0;
            for block in &grid.blocks {
                let z = &grid.z[block.start..block.start + block.len];
                let mut mask = 0;
                for atom in &atoms {
                    let dx = block.x - atom.position.x;
                    let dy = block.y - atom.position.y;
                    // SAFETY: AVX2 was checked and each stored block has <=64 nodes.
                    mask |= unsafe {
                        row_mask_avx2(z, atom.position.z, dx * dx + dy * dy, atom.radius_squared)
                    };
                }
                for (offset, &z) in z.iter().enumerate() {
                    let point = grid.points[cursor];
                    assert_eq!(
                        [block.x, block.y, z].map(f32::to_bits),
                        point.to_array().map(f32::to_bits)
                    );
                    let expected = atoms
                        .iter()
                        .any(|a| point.distance_squared(a.position) <= a.radius_squared);
                    assert_eq!((mask >> offset) & 1 != 0, expected);
                    assert_eq!((block.positive >> offset) & 1 != 0, point.z >= 0.0);
                    assert_eq!(block.quadrant, quadrant_index(point));
                    cursor += 1;
                }
            }
            assert_eq!(cursor, grid.points.len());
            assert_occupancy_bits_match(&grid.points, &atoms, radius);
        }
    }

    #[test]
    #[cfg(any(target_arch = "x86", target_arch = "x86_64"))]
    fn avx2_masks_preserve_every_tail_and_floating_boundary() {
        if !std::is_x86_feature_detected!("avx2") {
            return;
        }
        let samples = [
            0.0_f32,
            -0.0,
            1.0,
            f32::from_bits(1.0_f32.to_bits() + 1),
            f32::from_bits(1.0_f32.to_bits() - 1),
            -1.0,
            0.0001,
            -0.0001,
            f32::from_bits(1),
            f32::MAX,
            f32::INFINITY,
            f32::NEG_INFINITY,
            f32::NAN,
        ];
        let z: Vec<_> = (0..64).map(|i| samples[i % samples.len()]).collect();
        for length in 0..=64 {
            for center in [0.0_f32, 0.0001, 1.0, 1.0e20] {
                for xy in [
                    0.0_f32,
                    1.0,
                    f32::from_bits(1.0_f32.to_bits() - 1),
                    f32::INFINITY,
                    f32::NAN,
                ] {
                    for radius in [
                        0.0_f32,
                        1.0,
                        f32::from_bits(1.0_f32.to_bits() + 1),
                        f32::INFINITY,
                    ] {
                        let expected =
                            z[..length]
                                .iter()
                                .enumerate()
                                .fold(0_u64, |mask, (i, value)| {
                                    let dz = value - center;
                                    mask | (u64::from(xy + dz * dz <= radius) << i)
                                });
                        // SAFETY: AVX2 was checked; the input contains at most 64 values.
                        let actual = unsafe { row_mask_avx2(&z[..length], center, xy, radius) };
                        assert_eq!(
                            actual, expected,
                            "length={length} center={center} xy={xy} radius={radius}"
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn cached_grid_preserves_nodes_keys_and_thread_independence() {
        let original = BuriedVolumeConfig::default();
        let first = reusable_integration_grid(original);
        assert_eq!(first.points, integration_grid(original));
        assert!(Rc::ptr_eq(&first, &reusable_integration_grid(original)));
        // Settings unrelated to grid geometry must not allocate another grid.
        let other_radii = BuriedVolumeConfig {
            radii_scale: 1.0,
            include_hydrogens: true,
            ..original
        };
        assert!(Rc::ptr_eq(&first, &reusable_integration_grid(other_radii)));
        for changed in [
            BuriedVolumeConfig {
                sphere_radius: 2.5,
                ..original
            },
            BuriedVolumeConfig {
                density: 0.08,
                ..original
            },
            original,
        ] {
            assert_eq!(
                reusable_integration_grid(changed).points,
                integration_grid(changed)
            );
        }
        let independent =
            std::thread::spawn(move || reusable_integration_grid(original).as_ref().clone())
                .join()
                .unwrap();
        assert_eq!(*first, independent);
    }

    #[test]
    fn oversized_grid_is_not_retained() {
        let small = BuriedVolumeConfig::default();
        let first = reusable_integration_grid(small);
        let large = BuriedVolumeConfig {
            density: 0.00015625,
            ..small
        };
        let large_grid = reusable_integration_grid(large);
        assert!(large_grid.capacity() * std::mem::size_of::<Vec3>() > 8 * 1024 * 1024);
        assert_eq!(Rc::strong_count(&large_grid), 1);
        assert!(Rc::ptr_eq(&first, &reusable_integration_grid(small)));
    }

    #[test]
    fn radius_cache_reuses_exact_keys_and_evicts_with_bounded_storage() {
        GRID_CACHE.with(|cache| cache.borrow_mut().clear());
        let config = BuriedVolumeConfig::default();
        let first = reusable_integration_grid(config);
        let other = BuriedVolumeConfig {
            sphere_radius: 2.5,
            ..config
        };
        let second = reusable_integration_grid(other);
        assert!(Rc::ptr_eq(&first, &reusable_integration_grid(config)));
        assert!(Rc::ptr_eq(&second, &reusable_integration_grid(other)));
        for i in 0..32 {
            let changed = BuriedVolumeConfig {
                sphere_radius: 1.0 + i as f32 * 0.125,
                ..config
            };
            let grid = reusable_integration_grid(changed);
            assert_eq!(grid.points, integration_grid(changed));
            GRID_CACHE.with(|cache| {
                let cache = cache.borrow();
                assert!(cache.len() <= 8);
                assert!(
                    cache
                        .iter()
                        .map(|(_, grid)| grid.retained_bytes())
                        .sum::<usize>()
                        <= 8 * 1024 * 1024
                );
            });
        }
        assert_eq!(Rc::strong_count(&first), 1);
        assert_eq!(Rc::strong_count(&second), 1);
        let adjacent = BuriedVolumeConfig {
            sphere_radius: f32::from_bits(config.sphere_radius.to_bits() + 1),
            ..config
        };
        assert!(!Rc::ptr_eq(
            &reusable_integration_grid(config),
            &reusable_integration_grid(adjacent)
        ));
    }

    fn atom(element: &str, position: Vec3) -> Atom {
        Atom::new(element, position)
    }

    fn phosphine() -> Molecule {
        Molecule {
            atoms: vec![
                atom("P", Vec3::ZERO),
                atom("C", Vec3::new(1.4, 0.0, 0.45)),
                atom("C", Vec3::new(-0.7, 1.212, 0.45)),
                atom("C", Vec3::new(-0.7, -1.212, 0.45)),
                atom("C", Vec3::new(2.8, 0.0, 0.7)),
            ],
        }
    }

    #[test]
    fn descriptor_is_finite_and_volume_is_partitioned() {
        let params =
            BuriedVolumeCalculator::compute(&phosphine(), 0, 1, BuriedVolumeConfig::default())
                .unwrap();
        assert!(params.buried_volume.is_finite() && params.buried_volume > 0.0);
        assert!(params.percent_buried_volume > 0.0 && params.percent_buried_volume < 100.0);
        assert!((params.near_vbur + params.far_vbur - params.buried_volume).abs() < 0.5);
        assert!(params.qvbur_min <= params.qvbur_max);
        assert!(params.ovbur_min <= params.ovbur_max);
    }

    #[test]
    fn descriptor_is_rotation_and_translation_invariant() {
        let source = phosphine();
        let rotation = glam::Quat::from_rotation_y(0.73) * glam::Quat::from_rotation_z(-1.21);
        let translation = Vec3::new(5.0, -3.0, 1.5);
        let transformed = Molecule {
            atoms: source
                .atoms
                .iter()
                .map(|source_atom| {
                    atom(
                        source_atom.element.as_str(),
                        rotation * source_atom.position + translation,
                    )
                })
                .collect(),
        };
        let first =
            BuriedVolumeCalculator::compute(&source, 0, 1, BuriedVolumeConfig::default()).unwrap();
        let second =
            BuriedVolumeCalculator::compute(&transformed, 0, 1, BuriedVolumeConfig::default())
                .unwrap();
        assert!((first.buried_volume - second.buried_volume).abs() < 1.0e-4);
        assert!((first.max_delta_qvbur - second.max_delta_qvbur).abs() < 1.0e-4);
    }

    #[test]
    fn accepts_an_explicit_quantum_coordination_center() {
        let molecule = phosphine();
        let inferred =
            BuriedVolumeCalculator::compute(&molecule, 0, 1, BuriedVolumeConfig::default())
                .unwrap();
        let explicit = BuriedVolumeCalculator::compute_with_center(
            &molecule,
            0,
            1,
            Vec3::new(0.0, 0.0, -2.1),
            BuriedVolumeConfig::default(),
        )
        .unwrap();
        assert!((inferred.buried_volume - explicit.buried_volume).abs() < 1.0e-4);
        assert!((inferred.max_delta_qvbur - explicit.max_delta_qvbur).abs() < 1.0e-4);
    }

    #[test]
    fn ensemble_aggregation_tracks_vbur_minimum_conformer() {
        let conformers = [
            BuriedVolumeParams {
                buried_volume: 20.0,
                max_delta_qvbur: 4.0,
                ..BuriedVolumeParams::default()
            },
            BuriedVolumeParams {
                buried_volume: 15.0,
                max_delta_qvbur: 7.0,
                ..BuriedVolumeParams::default()
            },
        ];
        let ensemble = BuriedVolumeCalculator::aggregate(&conformers, &[0.25, 0.75]).unwrap();
        assert_eq!(ensemble.vbur_boltz, 16.25);
        assert_eq!(ensemble.vbur_delta, 5.0);
        assert_eq!(ensemble.max_delta_qvbur_vburminconf, 7.0);
        assert_eq!(ensemble.conformer_count, 2);
    }

    fn primary_phosphine() -> Molecule {
        // R–PH2: one heavy (C) substituent plus two bonded hydrogens. The two
        // nearest *heavy* atoms after the bonded carbon are non-bonded ring
        // carbons, so the legacy nearest-heavy rule mis-framed this donor.
        Molecule {
            atoms: vec![
                atom("P", Vec3::ZERO),
                atom("C", Vec3::new(1.5, 0.0, 0.6)),
                atom("H", Vec3::new(-0.6, 1.1, 0.55)),
                atom("H", Vec3::new(-0.6, -1.1, 0.55)),
                // Distal ring carbons, closer than nothing but not bonded to P.
                atom("C", Vec3::new(2.6, 0.9, 0.9)),
                atom("C", Vec3::new(2.6, -0.9, 0.9)),
                atom("C", Vec3::new(3.9, 0.0, 1.2)),
            ],
        }
    }

    #[test]
    fn primary_phosphine_uses_bonded_hydrogens_not_distal_heavy_atoms() {
        // The bonded set is {C, H, H}; the two distal ring carbons must be
        // excluded. A correct frame yields a finite, strictly positive
        // asymmetry instead of the spurious zero the nearest-heavy rule gave.
        let neighbors = donor_neighbor_indices(&primary_phosphine(), 0, 1).unwrap();
        let mut sorted = neighbors;
        sorted.sort_unstable();
        assert_eq!(sorted, [1, 2, 3]);
        let params = BuriedVolumeCalculator::compute(
            &primary_phosphine(),
            0,
            1,
            BuriedVolumeConfig::default(),
        )
        .unwrap();
        assert!(params.max_delta_qvbur > 0.0);
        assert!(params.buried_volume.is_finite() && params.buried_volume > 0.0);
    }

    #[test]
    fn non_trivalent_donor_is_rejected() {
        // Only the bonded carbon and one hydrogen: a two-coordinate donor that
        // cannot define the three-orientation frame.
        let molecule = Molecule {
            atoms: vec![
                atom("P", Vec3::ZERO),
                atom("C", Vec3::new(1.5, 0.0, 0.6)),
                atom("H", Vec3::new(-0.7, 1.0, 0.5)),
                atom("C", Vec3::new(3.9, 0.0, 1.2)),
            ],
        };
        let error = donor_neighbor_indices(&molecule, 0, 1).unwrap_err();
        assert!(error.to_string().contains("trivalent"));
    }

    #[test]
    fn rejects_invalid_inputs() {
        let error =
            BuriedVolumeCalculator::compute(&phosphine(), 8, 1, BuriedVolumeConfig::default())
                .unwrap_err();
        assert!(error.to_string().contains("out of bounds"));
    }

    fn assert_sterimol_validation_matches_full(
        molecule: &Molecule,
        donor: usize,
        reference: usize,
        config: BuriedVolumeConfig,
    ) -> Result<(), BuriedVolumeError> {
        let expected =
            BuriedVolumeCalculator::compute(molecule, donor, reference, config).map(|_| ());
        let actual =
            BuriedVolumeCalculator::validate_for_sterimol(molecule, donor, reference, config);
        assert_eq!(actual, expected, "configuration: {config:?}");
        actual
    }

    #[test]
    fn sterimol_validation_accepts_valid_symmetric_and_empty_occupancy() {
        let molecule = phosphine();
        // The donor covers every voxel, so every orientation has exactly equal
        // quadrants. Occupancy symmetry is not a degenerate geometric frame.
        let symmetric = BuriedVolumeConfig {
            sphere_radius: 0.5,
            density: 0.001,
            center_distance: 0.1,
            ..BuriedVolumeConfig::default()
        };
        assert_sterimol_validation_matches_full(&molecule, 0, 1, symmetric).unwrap();
        let result = BuriedVolumeCalculator::compute(&molecule, 0, 1, symmetric).unwrap();
        assert!(result.buried_volume > 0.0);
        assert_eq!(result.max_delta_qvbur, 0.0);

        // Zero occupied volume is accepted even though quadrant differences
        // are also zero. It must not be mistaken for the positive-volume case.
        let empty = BuriedVolumeConfig {
            center_distance: 1000.0,
            ..BuriedVolumeConfig::default()
        };
        let full = BuriedVolumeCalculator::compute(&molecule, 0, 1, empty).unwrap();
        assert_eq!(full.buried_volume, 0.0);
        assert_eq!(full.max_delta_qvbur, 0.0);
        assert_sterimol_validation_matches_full(&molecule, 0, 1, empty).unwrap();
    }

    #[test]
    fn sterimol_validation_checks_later_frames_after_an_occupancy_witness() {
        let molecule = Molecule {
            atoms: vec![
                atom("P", Vec3::ZERO),
                atom("C", Vec3::new(1.5, 0.0, 0.0)),
                atom("C", Vec3::new(-1.5, 0.0, 0.0)),
                atom("C", Vec3::new(0.0, 0.0, 1.5)),
                atom("C", Vec3::new(2.7, 0.8, 0.4)),
            ],
        };
        let config = BuriedVolumeConfig::default();
        let (neighbors, center) = donor_geometry(&molecule, 0, 1, config).unwrap();
        assert_eq!(neighbors, [1, 2, 3]);
        let basis = coordinate_basis(&molecule, 0, neighbors[0], center).unwrap();
        let atoms = aligned_atoms(&molecule, center, basis, config).unwrap();
        let sphere = integration_grid(config);
        let volumes = occupied_volumes(&sphere, &atoms, config.sphere_radius);
        let q = volumes.quadrants;
        let first_delta = (0..4)
            .map(|index| (q[index] - q[(index + 3) % 4]).abs())
            .fold(0.0_f32, f32::max);
        assert!(first_delta > 0.0, "fixture must prove a first-scan witness");
        let error = assert_sterimol_validation_matches_full(&molecule, 0, 1, config).unwrap_err();
        assert!(error.to_string().contains("collinear"));
    }

    #[test]
    fn sterimol_validation_preserves_configuration_and_atom_error_order() {
        let molecule = phosphine();
        let default = BuriedVolumeConfig::default();
        for invalid in [0.0, -1.0, f32::NAN, f32::INFINITY] {
            for config in [
                BuriedVolumeConfig {
                    sphere_radius: invalid,
                    ..default
                },
                BuriedVolumeConfig {
                    density: invalid,
                    ..default
                },
                BuriedVolumeConfig {
                    center_distance: invalid,
                    ..default
                },
                BuriedVolumeConfig {
                    radii_scale: invalid,
                    ..default
                },
            ] {
                assert!(
                    assert_sterimol_validation_matches_full(&molecule, 99, 99, config).is_err()
                );
            }
        }
        for (donor, reference) in [(99, 1), (0, 99), (0, 0), (0, 4)] {
            assert!(
                assert_sterimol_validation_matches_full(&molecule, donor, reference, default)
                    .is_err()
            );
        }
        let mut invalid_donor = molecule.clone();
        invalid_donor.atoms[0].position.x = f32::NAN;
        assert!(
            assert_sterimol_validation_matches_full(&invalid_donor, 0, 1, default)
                .unwrap_err()
                .to_string()
                .contains("donor coordinate")
        );
        let mut invalid_radius = molecule.clone();
        invalid_radius.atoms[4].vdw_radius = 0.0;
        assert!(
            assert_sterimol_validation_matches_full(&invalid_radius, 0, 1, default)
                .unwrap_err()
                .to_string()
                .contains("coordinates or radius")
        );

        let mut invalid_hydrogen = molecule;
        invalid_hydrogen
            .atoms
            .push(atom("H", Vec3::splat(f32::NAN)));
        assert_sterimol_validation_matches_full(&invalid_hydrogen, 0, 1, default).unwrap();
        assert!(
            assert_sterimol_validation_matches_full(
                &invalid_hydrogen,
                0,
                1,
                BuriedVolumeConfig {
                    include_hydrogens: true,
                    ..default
                },
            )
            .unwrap_err()
            .to_string()
            .contains("coordinates or radius")
        );
    }

    #[test]
    fn sterimol_validation_matches_extreme_but_bounded_grid_configurations() {
        let molecule = phosphine();
        let default = BuriedVolumeConfig::default();
        // Keep grid allocations bounded while exercising underflow, overflow
        // in scaled radii/coordinates, an empty grid, and adjacent f32 settings.
        for config in [
            BuriedVolumeConfig {
                sphere_radius: f32::MIN_POSITIVE,
                ..default
            },
            BuriedVolumeConfig {
                sphere_radius: f32::from_bits(1),
                ..default
            },
            BuriedVolumeConfig {
                radii_scale: f32::MAX,
                ..default
            },
            BuriedVolumeConfig {
                center_distance: f32::MAX,
                ..default
            },
            BuriedVolumeConfig {
                density: f32::MAX,
                ..default
            },
            BuriedVolumeConfig {
                radii_scale: f32::from_bits(default.radii_scale.to_bits() - 1),
                ..default
            },
            BuriedVolumeConfig {
                radii_scale: f32::from_bits(default.radii_scale.to_bits() + 1),
                ..default
            },
        ] {
            let _ = assert_sterimol_validation_matches_full(&molecule, 0, 1, config);
        }
    }

    #[test]
    fn sterimol_validation_matches_deterministic_perturbed_geometries() {
        let mut state = 0x4d595df4d0f33173_u64;
        let mut next = || {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            ((state >> 40) as f32 / (1_u32 << 24) as f32 - 0.5) * 0.3
        };
        for index in 0..32 {
            let mut molecule = if index % 2 == 0 {
                phosphine()
            } else {
                primary_phosphine()
            };
            for atom in &mut molecule.atoms {
                atom.position += Vec3::new(next(), next(), next());
            }
            let config = BuriedVolumeConfig {
                density: 0.04,
                center_distance: 2.1 + next(),
                radii_scale: 1.17 + next(),
                include_hydrogens: index % 3 == 0,
                ..BuriedVolumeConfig::default()
            };
            let _ = assert_sterimol_validation_matches_full(&molecule, 0, 1, config);
        }
    }

    // Frozen pre-optimization loop: keep the original glam distance predicate
    // independent of the row cache and its scalar prefix implementation.
    fn occupied_volumes_reference(
        sphere: &[Vec3],
        atoms: &[AlignedAtom],
        sphere_radius: f32,
    ) -> OccupiedVolumes {
        let mut occupied_total = 0_usize;
        let mut quadrant_total = [0_usize; 4];
        let mut quadrant_occupied = [0_usize; 4];
        let mut octant_total = [0_usize; 8];
        let mut octant_occupied = [0_usize; 8];
        for point in sphere {
            let quadrant = quadrant_index(*point);
            let octant = octant_index(*point);
            quadrant_total[quadrant] += 1;
            octant_total[octant] += 1;
            let occupied = atoms
                .iter()
                .any(|atom| point.distance_squared(atom.position) <= atom.radius_squared);
            if occupied {
                occupied_total += 1;
                quadrant_occupied[quadrant] += 1;
                octant_occupied[octant] += 1;
            }
        }
        let volume = sphere_volume(sphere_radius);
        let quadrants = std::array::from_fn(|index| {
            occupied_fraction(quadrant_occupied[index], quadrant_total[index]) * volume / 4.0
        });
        let octants = std::array::from_fn(|index| {
            occupied_fraction(octant_occupied[index], octant_total[index]) * volume / 8.0
        });
        let near_vbur = octants[4..].iter().sum();
        let far_vbur = octants[..4].iter().sum();
        OccupiedVolumes {
            buried_volume: occupied_fraction(occupied_total, sphere.len()) * volume,
            quadrants,
            octants,
            near_vbur,
            far_vbur,
        }
    }

    fn assert_occupancy_bits_match(sphere: &[Vec3], atoms: &[AlignedAtom], radius: f32) {
        let actual = occupied_volumes(sphere, atoms, radius);
        let expected = occupied_volumes_reference(sphere, atoms, radius);
        let all_bits = |result: OccupiedVolumes| {
            let mut fields = vec![result.buried_volume, result.near_vbur, result.far_vbur];
            fields.extend(result.quadrants);
            fields.extend(result.octants);
            fields.into_iter().map(f32::to_bits).collect::<Vec<_>>()
        };
        let expected = all_bits(expected);
        assert_eq!(all_bits(actual), expected);
        assert_eq!(
            all_bits(occupied_volumes_scalar(sphere, atoms, radius)),
            expected
        );
        let prepared = PreparedGrid::new(sphere.to_vec());
        assert_eq!(
            all_bits(occupied_grid_volumes(&prepared, atoms, radius)),
            expected
        );
    }

    #[test]
    fn row_occupancy_preserves_adjacent_float_boundary_decisions() {
        let points = [
            Vec3::new(0.5, 0.75, -0.25),
            Vec3::new(0.5, 0.75, 0.0),
            Vec3::new(0.5, 0.75, 0.25),
            Vec3::new(0.5, 0.75, f32::from_bits(0.25_f32.to_bits() + 1)),
            Vec3::new(-0.5, -0.75, -0.25),
        ];
        for point in points {
            let distance_squared = point.distance_squared(Vec3::ZERO);
            for radius_squared in [
                f32::from_bits(distance_squared.to_bits() - 1),
                distance_squared,
                f32::from_bits(distance_squared.to_bits() + 1),
            ] {
                let atoms = [AlignedAtom {
                    position: Vec3::ZERO,
                    radius_squared,
                }];
                // Compare the individual predicate, and the same atom across
                // repeated XY rows with boundaries on either side of equality.
                assert_occupancy_bits_match(&[point], &atoms, 3.5);
                assert_occupancy_bits_match(&points, &atoms, 3.5);
            }
        }
    }

    #[test]
    fn row_occupancy_preserves_signed_zero_subnormal_and_nonfinite_arithmetic() {
        let values = [
            0.0,
            -0.0,
            f32::from_bits(1),
            -f32::from_bits(1),
            f32::MIN_POSITIVE,
            -f32::MIN_POSITIVE,
            1.0,
            -1.0,
            1.0e20,
            -1.0e20,
            f32::MAX,
            -f32::MAX,
            f32::INFINITY,
            f32::NEG_INFINITY,
            f32::NAN,
            f32::from_bits(0x7fc00001),
        ];
        let mut points = Vec::new();
        for (index, &x) in values.iter().enumerate() {
            for &z in &values {
                points.push(Vec3::new(x, values[(index + 1) % values.len()], z));
            }
        }
        for (index, &x) in values.iter().enumerate() {
            for radius_squared in [
                0.0,
                -0.0,
                -1.0,
                f32::from_bits(1),
                f32::MIN_POSITIVE,
                1.0,
                f32::MAX,
                f32::INFINITY,
                f32::NAN,
            ] {
                let atom = AlignedAtom {
                    position: Vec3::new(x, values[(index + 2) % values.len()], 0.0),
                    radius_squared,
                };
                assert_occupancy_bits_match(&points, &[atom], 3.5);
            }
        }
        // Cover an underflowed XY prefix followed by a nonzero subnormal sum.
        let atom = AlignedAtom {
            position: Vec3::ZERO,
            radius_squared: 1.0e-40,
        };
        let tiny = [Vec3::new(1.0e-22, -1.0e-22, 1.0e-20), Vec3::ZERO];
        assert_occupancy_bits_match(&tiny, &[atom], 3.5);
    }

    #[test]
    fn row_occupancy_handles_lazy_extension_row_resets_and_dense_first_hits() {
        let atoms = [
            AlignedAtom {
                position: Vec3::new(0.0, 0.0, 1.0),
                radius_squared: 0.01,
            },
            AlignedAtom {
                position: Vec3::new(20.0, 20.0, 0.0),
                radius_squared: 0.01,
            },
            AlignedAtom {
                position: Vec3::new(0.0, 0.0, -1.0),
                radius_squared: 0.01,
            },
            AlignedAtom {
                position: Vec3::new(0.0, 0.0, 2.0),
                radius_squared: 0.01,
            },
        ];
        let points = [
            Vec3::new(0.0, 0.0, 1.0),
            Vec3::new(0.0, 0.0, -1.0),
            Vec3::new(0.0, 0.0, 2.0),
            Vec3::new(0.0, 0.0, 1.0),
            Vec3::new(0.0, 0.0, 10.0),
            Vec3::new(20.0, 20.0, 0.0),
            Vec3::new(-0.0, 0.0, -1.0),
            Vec3::new(0.0, 0.0, 2.0),
        ];
        assert_occupancy_bits_match(&points, &atoms, 3.5);
        let reversed: Vec<_> = points.into_iter().rev().collect();
        assert_occupancy_bits_match(&reversed, &atoms, 3.5);
        assert_occupancy_bits_match(&points, &[], 3.5);
        assert_occupancy_bits_match(&[], &atoms, 3.5);
        let mut dense = vec![AlignedAtom {
            position: Vec3::ZERO,
            radius_squared: 1000.0,
        }];
        dense.extend((0..2000).map(|index| AlignedAtom {
            position: Vec3::splat(index as f32),
            radius_squared: 1.0,
        }));
        assert_occupancy_bits_match(&points, &dense, 3.5);
    }

    #[test]
    fn row_occupancy_matches_random_atoms_and_non_grid_point_order() {
        let mut state = 0xfedcba9876543210_u64;
        let mut next = || {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            (state >> 40) as f32 / (1_u32 << 24) as f32
        };
        for case in 0..48 {
            let atoms = (0..case % 31 + 1)
                .map(|_| AlignedAtom {
                    position: Vec3::new(next() * 6.0 - 3.0, next() * 6.0 - 3.0, next() * 6.0 - 3.0),
                    radius_squared: next() * 5.0,
                })
                .collect::<Vec<_>>();
            let mut points = Vec::new();
            for _ in 0..12 {
                let x = next() * 7.0 - 3.5;
                let y = next() * 7.0 - 3.5;
                for _ in 0..16 {
                    points.push(Vec3::new(x, y, next() * 7.0 - 3.5));
                }
            }
            assert_occupancy_bits_match(&points, &atoms, 3.5);
            // Rotate and swap arbitrary rows/points without restoring grid order.
            points.rotate_left(case + 1);
            points.swap(0, 100);
            points.swap(55, 140);
            assert_occupancy_bits_match(&points, &atoms, 3.5);
        }
    }

    #[test]
    fn row_occupancy_matches_all_real_conformer_orientations_bitwise() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("data/conformers");
        let config = BuriedVolumeConfig::default();
        let sphere = integration_grid(config);
        let mut geometries = 0;
        for directory in std::fs::read_dir(root).unwrap() {
            let directory = directory.unwrap().path();
            if !directory.is_dir() {
                continue;
            }
            for entry in std::fs::read_dir(directory).unwrap() {
                let path = entry.unwrap().path();
                if path.extension().and_then(|value| value.to_str()) != Some("xyz") {
                    continue;
                }
                let molecule = super::super::parse_coordinate_file(&path)
                    .unwrap()
                    .remove(0);
                let donor = molecule
                    .atoms
                    .iter()
                    .position(|atom| atom.element == "P")
                    .unwrap();
                let reference = bonded_neighbors(&molecule, donor)
                    .into_iter()
                    .find(|(_, index)| molecule.atoms[*index].element != "H")
                    .unwrap()
                    .1;
                let (neighbors, center) =
                    donor_geometry(&molecule, donor, reference, config).unwrap();
                for plane in neighbors {
                    let basis = coordinate_basis(&molecule, donor, plane, center).unwrap();
                    let atoms = aligned_atoms(&molecule, center, basis, config).unwrap();
                    assert_occupancy_bits_match(&sphere, &atoms, config.sphere_radius);
                }
                geometries += 1;
            }
        }
        assert!(geometries >= 56);
    }
}

#[cfg(test)]
#[path = "buried_volume/aggregation_remediation_tests.rs"]
mod aggregation_remediation_tests;

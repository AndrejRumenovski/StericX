//! Integrated, provenance-bound feature extraction. Existing free-ligand APIs
//! and defaults are unchanged. This API requires an explicit scientific frame.
use crate::coordination::{AtomSelection, ComplexDefinition, MetalComplex, MetalFrame};
use crate::electronic::{self, ElectronicResult};
use crate::geometry::*;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
mod ensemble;
pub use ensemble::{FeatureEnsemble, FeatureStatistics, FeatureWeighting, aggregate_features};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum GeometryDefinition {
    FreeLigand {
        donor_index: usize,
        neighbors: [usize; 3],
        plane_index: usize,
    },
    MetalComplex {
        definition: ComplexDefinition,
        selection: AtomSelection,
        frame: MetalFrame,
    },
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum ElectronicInput {
    ValidatedExport {
        result: Box<ElectronicResult>,
    },
    Xtb640 {
        json: String,
        stdout: String,
        stderr: String,
        exit_code: i32,
        wbo: Option<String>,
        provenance: Box<electronic::CalculationProvenance>,
        atomic_numbers: Vec<u8>,
        atom_labels: Vec<String>,
    },
}
impl ElectronicInput {
    pub fn parse(&self) -> Result<ElectronicResult, String> {
        match self {
            Self::ValidatedExport { result } => {
                electronic::validate(result).map_err(|e| e.to_string())?;
                Ok(*result.clone())
            }
            Self::Xtb640 {
                json,
                stdout,
                stderr,
                exit_code,
                wbo,
                provenance,
                atomic_numbers,
                atom_labels,
            } => electronic::parsers::parse_xtb_6_4(
                electronic::parsers::XtbArtifacts {
                    json,
                    stdout,
                    stderr,
                    exit_code: *exit_code,
                    wbo: wbo.as_deref(),
                },
                *provenance.clone(),
                atomic_numbers.clone(),
                atom_labels.clone(),
            )
            .map_err(|e| e.to_string()),
        }
    }
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FeatureRequest {
    pub identity: String,
    pub xyz: String,
    pub geometry_provenance: String,
    pub definition: GeometryDefinition,
    pub config: BuriedVolumeConfig,
    /// None omits costly certified integrals without manufacturing estimates.
    pub certified: Option<CertifiedVolumeOptions>,
    pub profile_radii: Vec<f64>,
    pub electronic: Option<ElectronicInput>,
}
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct Feature {
    pub unit: String,
    pub value: Option<f64>,
    /// Only a numerical integration certificate, never chemical uncertainty.
    pub numerical_error_bound: Option<f64>,
    pub source: String,
}
#[derive(Clone, Debug, Serialize)]
pub struct FeatureRow {
    pub schema_version: u32,
    pub identity: String,
    pub geometry_sha256: String,
    pub geometry_provenance: String,
    pub definition: GeometryDefinition,
    pub config: BuriedVolumeConfig,
    pub selected_atom_indices: Vec<usize>,
    pub axes: [[f32; 3]; 3],
    pub features: BTreeMap<String, Feature>,
    pub electronic_provenance: Option<electronic::CalculationProvenance>,
    pub electronic_result: Option<ElectronicResult>,
    pub certified: Option<CertifiedRegionalVolumeResult>,
    pub radius_profile: Option<CertifiedRadiusProfile>,
    pub warnings: Vec<String>,
}
fn add(
    f: &mut BTreeMap<String, Feature>,
    name: impl Into<String>,
    unit: &str,
    value: Option<f64>,
    error: Option<f64>,
    source: &str,
) {
    f.insert(
        name.into(),
        Feature {
            unit: unit.into(),
            value,
            numerical_error_bound: error,
            source: source.into(),
        },
    );
}
const ELEMENTS: &str = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og";

pub fn extract(request: &FeatureRequest) -> Result<FeatureRow, String> {
    if request.identity.trim().is_empty() || request.geometry_provenance.trim().is_empty() {
        return Err("identity and geometry provenance are required".into());
    }
    if request.certified.is_none() && !request.profile_radii.is_empty() {
        return Err("radius certificates require explicit integration options".into());
    }
    let mol = parse_xyz(&request.xyz).map_err(|e| e.to_string())?;
    let hash = crate::digest::sha256_hex(request.xyz.as_bytes());
    let electronic = request
        .electronic
        .as_ref()
        .map(ElectronicInput::parse)
        .transpose()?;
    if let Some(e) = &electronic {
        if e.provenance.geometry_sha256 != hash
            || e.provenance.molecular_identity != request.identity
        {
            return Err("electronic identity/geometry digest does not match steric input".into());
        }
        if e.atomic_numbers.len() != mol.atoms.len()
            || e.atomic_numbers.iter().zip(&mol.atoms).any(|(&z, a)| {
                ELEMENTS.split_whitespace().nth(z as usize - 1) != Some(a.element.as_str())
            })
        {
            return Err("electronic atom order differs from geometry".into());
        }
    }
    let mut f = BTreeMap::new();
    let mut warnings = Vec::new();
    let (grid, sterimol, selected, donor, certified, profile) = match &request.definition {
        GeometryDefinition::FreeLigand {
            donor_index,
            neighbors,
            plane_index,
        } => {
            if !neighbors.contains(plane_index) {
                return Err("free-ligand plane must be an explicit donor neighbor".into());
            }
            let center =
                coordination_center_with_neighbors(&mol, *donor_index, *neighbors, request.config)
                    .map_err(|e| e.to_string())?;
            let grid = BuriedVolumeCalculator::compute_explicit_frame(
                &mol,
                &mol,
                *donor_index,
                *plane_index,
                center,
                request.config,
            )
            .map_err(|e| e.to_string())?;
            let sterimol = SterimolCalculator::compute_with_dummy(&mol, *donor_index, center)
                .map_err(|e| e.to_string())?;
            let frame = BuriedVolumeCalculator::prepare_certified_frame(
                &mol,
                *donor_index,
                *plane_index,
                center,
                request.config.radii_scale as f64,
                request.config.include_hydrogens,
            )
            .map_err(|e| e.to_string())?;
            let certificate = request
                .certified
                .map(|o| frame.compute_regions(request.config.sphere_radius as f64, o))
                .transpose()
                .map_err(|e| e.to_string())?;
            let profile = request
                .certified
                .filter(|_| !request.profile_radii.is_empty())
                .map(|o| frame.compute_radius_profile(&request.profile_radii, o))
                .transpose()
                .map_err(|e| e.to_string())?;
            (
                grid,
                Some(sterimol),
                (0..mol.atoms.len()).collect(),
                *donor_index,
                certificate,
                profile,
            )
        }
        GeometryDefinition::MetalComplex {
            definition,
            selection,
            frame,
        } => {
            if definition.identity != request.identity {
                return Err("complex identity does not match feature identity".into());
            }
            if electronic.as_ref().is_some_and(|e| {
                e.provenance.formal_charge != definition.formal_charge
                    || e.provenance.multiplicity != definition.multiplicity
            }) {
                return Err(
                    "electronic charge/multiplicity differs from complex declaration".into(),
                );
            }
            let complex = MetalComplex::new(&mol, definition).map_err(|e| e.to_string())?;
            let geom = complex.geometry();
            add(
                &mut f,
                "coordination.number",
                "count",
                Some(geom.coordination_number as f64),
                None,
                "explicit donor mapping",
            );
            for d in geom.distances {
                add(
                    &mut f,
                    format!("coordination.distance.atom{}", d.donor_index),
                    "angstrom",
                    Some(d.distance_angstrom),
                    None,
                    "explicit donor mapping",
                );
            }
            for a in geom.angles {
                add(
                    &mut f,
                    format!(
                        "coordination.{}.{}-{}",
                        if a.is_bite_angle {
                            "bite_angle"
                        } else {
                            "angle"
                        },
                        a.donors[0],
                        a.donors[1]
                    ),
                    "degree",
                    Some(a.degrees),
                    None,
                    "explicit donor mapping",
                );
            }
            for (name, v) in [
                ("square_planar_rms", geom.square_planar_angle_rms_degrees),
                ("tetrahedral_rms", geom.tetrahedral_angle_rms_degrees),
                ("linear_deviation", geom.linear_deviation_degrees),
            ] {
                add(
                    &mut f,
                    format!("coordination.{name}"),
                    "degree",
                    v,
                    None,
                    "sorted angle template residual; not a structure classifier",
                );
            }
            let prepared = complex
                .prepare(selection, frame)
                .map_err(|e| e.to_string())?;
            let grid = prepared
                .finite_grid(request.config)
                .map_err(|e| e.to_string())?;
            let sterimol = if prepared.atom_indices().contains(&frame.donor_index) {
                Some(prepared.sterimol().map_err(|e| e.to_string())?)
            } else {
                warnings.push(
                    "axis donor absent from occupancy selection: Sterimol unavailable".into(),
                );
                None
            };
            let certificate = request
                .certified
                .map(|o| {
                    prepared.certified_regions(
                        request.config.sphere_radius as f64,
                        request.config.radii_scale as f64,
                        request.config.include_hydrogens,
                        o,
                    )
                })
                .transpose()
                .map_err(|e| e.to_string())?;
            let profile = request
                .certified
                .filter(|_| !request.profile_radii.is_empty())
                .map(|o| {
                    prepared.radius_profile(
                        &request.profile_radii,
                        request.config.radii_scale as f64,
                        request.config.include_hydrogens,
                        o,
                    )
                })
                .transpose()
                .map_err(|e| e.to_string())?;
            (
                grid,
                sterimol,
                prepared.atom_indices().to_vec(),
                frame.donor_index,
                certificate,
                profile,
            )
        }
    };
    for (name, v) in [
        ("L", sterimol.map(|s| s.l)),
        ("B1", sterimol.map(|s| s.b1)),
        ("B5", sterimol.map(|s| s.b5)),
    ] {
        add(
            &mut f,
            format!("steric.{name}"),
            "angstrom",
            v.map(f64::from),
            None,
            "raw Sterimol; no +0.40 offset; unscaled radii; H included",
        );
    }
    let volume = 4. * std::f64::consts::PI * (request.config.sphere_radius as f64).powi(3) / 3.;
    add(
        &mut f,
        "steric.grid_vbur",
        "percent",
        Some(100. * grid.buried_volume as f64 / volume),
        None,
        "one explicit frame; finite grid without certified uncertainty",
    );
    for (region, values) in [
        ("quadrant", grid.quadrants.as_slice()),
        ("octant", grid.octants.as_slice()),
    ] {
        for (i, &v) in values.iter().enumerate() {
            let occupied = 100. * values.len() as f64 * v as f64 / volume;
            add(
                &mut f,
                format!("steric.{region}{i}.vbur"),
                "percent",
                Some(occupied),
                None,
                "own-region normalization; explicit axes",
            );
            add(
                &mut f,
                format!("steric.{region}{i}.accessibility"),
                "percent",
                Some(100. - occupied),
                None,
                "100 minus occupied regional percentage",
            );
        }
    }
    if let Some(c) = &certified {
        for (name, v) in std::iter::once(("total".to_string(), &c.total))
            .chain(
                c.quadrants
                    .iter()
                    .enumerate()
                    .map(|(i, v)| (format!("quadrant{i}"), v)),
            )
            .chain(
                c.octants
                    .iter()
                    .enumerate()
                    .map(|(i, v)| (format!("octant{i}"), v)),
            )
        {
            add(
                &mut f,
                format!("steric.certified.{name}"),
                "angstrom^3",
                Some(v.volume_angstrom3),
                Some(v.absolute_error_bound_angstrom3),
                "certified represented-sphere union; coordinate uncertainty excluded",
            );
        }
        if !c.target_met {
            warnings.push("certified integration budget exhausted: retain returned bounds".into());
        }
    }
    let electronic_provenance = electronic.as_ref().map(|e| e.provenance.clone());
    if let Some(e) = &electronic {
        let d = e.descriptors().map_err(|e| e.to_string())?;
        warnings.extend(d.warnings);
        for frontier in d.frontier {
            let channel = match frontier.channel {
                electronic::SpinChannel::Spatial => "spatial",
                electronic::SpinChannel::Alpha => "alpha",
                electronic::SpinChannel::Beta => "beta",
            };
            for (name, v) in [
                ("HOMO", frontier.homo_ev),
                ("LUMO", frontier.lumo_ev),
                ("gap", frontier.gap_ev),
                ("SOMO", frontier.highest_singly_occupied_ev),
            ] {
                add(
                    &mut f,
                    format!("electronic.{channel}.{name}"),
                    "eV",
                    v,
                    None,
                    "occupation-resolved external orbitals; gap is not an excitation energy",
                );
            }
        }
        add(
            &mut f,
            "electronic.dipole",
            "debye",
            d.dipole_magnitude_debye,
            None,
            "total external dipole in declared coordinate origin",
        );
        for (name, v) in [
            (
                "polarizability_isotropic",
                d.isotropic_polarizability_angstrom3,
            ),
            (
                "polarizability_anisotropy",
                d.anisotropy_polarizability_angstrom3,
            ),
        ] {
            add(
                &mut f,
                format!("electronic.{name}"),
                "angstrom^3",
                v,
                None,
                "external response tensor",
            );
        }
        for (name, v) in [
            ("min", d.esp_min_hartree_per_e),
            ("max", d.esp_max_hartree_per_e),
            ("mean", d.esp_mean_hartree_per_e),
        ] {
            add(
                &mut f,
                format!("electronic.esp.{name}"),
                "hartree/e",
                v,
                None,
                "external ESP; sampling definition retained in electronic input",
            );
        }
        for charges in &e.charges {
            let scheme = serde_json::to_value(charges.scheme).map_err(|e| e.to_string())?;
            let scheme = scheme.as_str().ok_or("invalid charge scheme")?;
            add(
                &mut f,
                format!("electronic.donor_charge.{scheme}"),
                "e",
                Some(charges.values_e[donor]),
                None,
                "mapped donor; scheme-specific external population analysis",
            );
            for (i, &v) in charges.values_e.iter().enumerate() {
                add(
                    &mut f,
                    format!("electronic.charge.{scheme}.atom{i}"),
                    "e",
                    Some(v),
                    None,
                    "source atom order; not a fixed-size predictive panel",
                );
            }
        }
        if let Some(b) = &e.bond_orders {
            let scheme = serde_json::to_value(b.scheme).map_err(|e| e.to_string())?;
            let scheme = scheme.as_str().ok_or("invalid bond scheme")?;
            for edge in &b.entries {
                add(
                    &mut f,
                    format!(
                        "electronic.bond_order.{scheme}.{}-{}",
                        edge.atoms[0], edge.atoms[1]
                    ),
                    "dimensionless",
                    Some(edge.value),
                    None,
                    "external reported edges; absent edges are missing",
                );
            }
        }
    } else {
        warnings.push("electronic calculation absent: no electronic values imputed".into());
    }
    Ok(FeatureRow {
        schema_version: 1,
        identity: request.identity.clone(),
        geometry_sha256: hash,
        geometry_provenance: request.geometry_provenance.clone(),
        definition: request.definition.clone(),
        config: request.config,
        selected_atom_indices: selected,
        axes: grid.axes,
        features: f,
        electronic_provenance,
        electronic_result: electronic,
        certified,
        radius_profile: profile,
        warnings,
    })
}

/// Independent requests use the current Rayon pool; callers may install one pool
/// with an explicit thread budget. Result order and individual failures are retained.
pub fn extract_batch(requests: &[FeatureRequest]) -> Vec<Result<FeatureRow, String>> {
    requests.par_iter().map(extract).collect()
}

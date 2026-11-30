//! Validated external electronic results; no quantum solver or inferred properties.
pub mod descriptors;
pub mod parsers;
pub mod provenance;
pub mod validation;

pub use descriptors::*;
pub use provenance::*;
pub use validation::{ElectronicError, validate};

use serde::{Deserialize, Serialize};

/// 2022 CODATA (NIST). Separate from historical thermodynamic constants.
pub const HARTREE_TO_EV: f64 = 27.211_386_245_981;
/// ea0 / debye; debye = 1e-21 / c C m, c exact in SI.
pub const ATOMIC_DIPOLE_TO_DEBYE: f64 = 8.478_353_619_8e-30 / (1.0e-21 / 299_792_458.0);
pub const BOHR_TO_ANGSTROM: f64 = 0.529_177_210_544;

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum EnergyUnit {
    Hartree,
    ElectronVolt,
}
impl EnergyUnit {
    pub fn to_ev(self, value: f64) -> f64 {
        match self {
            Self::Hartree => value * HARTREE_TO_EV,
            Self::ElectronVolt => value,
        }
    }
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum SpinChannel {
    Spatial,
    Alpha,
    Beta,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum OrbitalRepresentation {
    RestrictedClosedShell,
    Unrestricted,
    SpinUnresolved,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Orbitals {
    pub channel: SpinChannel,
    pub energies: Vec<f64>,
    pub occupations: Vec<f64>,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum ChargeScheme {
    Mulliken,
    Lowdin,
    Natural,
    Hirshfeld,
    Gfn2XtbAtomic,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AtomicCharges {
    pub scheme: ChargeScheme,
    /// Atom order is exactly ElectronicResult.atom_labels.
    pub values_e: Vec<f64>,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum DipoleUnit {
    AtomicUnit,
    Debye,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Dipole {
    pub vector: [f64; 3],
    pub unit: DipoleUnit,
    pub origin_angstrom: [f64; 3],
    /// Must specify the total nuclear-minus-electronic convention and coordinate frame.
    pub convention: String,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum PolarizabilityUnit {
    AtomicUnit,
    AngstromCubed,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Polarizability {
    /// Static dipole response alpha_ij = d mu_i / d F_j.
    pub tensor: [[f64; 3]; 3],
    pub unit: PolarizabilityUnit,
    pub calculation: String,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum BondOrderScheme {
    Wiberg,
    Mayer,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct BondOrder {
    pub atoms: [usize; 2],
    pub value: f64,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct BondOrders {
    pub scheme: BondOrderScheme,
    /// Absence of an edge is missing, not a zero bond order. Some tools print cutoffs.
    pub entries: Vec<BondOrder>,
    pub reporting_policy: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ElectrostaticPotential {
    pub points_angstrom: Vec<[f64; 3]>,
    /// Potential for a unit positive test charge, Eh/e (not an atomic charge).
    pub values_hartree_per_e: Vec<f64>,
    pub sampling_definition: String,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ElectronicResult {
    pub schema_version: u32,
    pub provenance: CalculationProvenance,
    pub converged: bool,
    pub atomic_numbers: Vec<u8>,
    pub atom_labels: Vec<String>,
    /// May be valence/effective electron count when the method uses ECPs or xTB.
    pub represented_electrons: u32,
    pub orbital_representation: OrbitalRepresentation,
    pub energy_unit: EnergyUnit,
    pub orbital_energy_unit: EnergyUnit,
    pub total_energy: f64,
    pub orbitals: Vec<Orbitals>,
    pub charges: Vec<AtomicCharges>,
    pub dipole: Option<Dipole>,
    pub polarizability: Option<Polarizability>,
    pub electrostatic_potential: Option<ElectrostaticPotential>,
    pub bond_orders: Option<BondOrders>,
    pub spin_squared: Option<f64>,
    /// Kept independently of the gap derived from orbital arrays.
    pub reported_gap_ev: Option<f64>,
}

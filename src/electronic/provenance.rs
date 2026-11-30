use serde::{Deserialize, Serialize};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CalculationProvenance {
    pub program: String,
    pub version: String,
    pub method: String,
    pub basis: String,
    pub ecp: String,
    pub dispersion: String,
    pub solvent: String,
    pub formal_charge: i32,
    pub multiplicity: u32,
    pub molecular_identity: String,
    pub geometry_sha256: String,
    pub source: String,
}

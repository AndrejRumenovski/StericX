//! Native xTB 6.4.0 JSON and the versioned PySCF export contract.
use super::*;
use crate::electronic::validation::{err, require};

/// Strict versioned export from the accompanying PySCF adapter, not arbitrary
/// PySCF console output. Missing quantities stay null/empty in that contract.
pub fn parse_pyscf_export(input: &str) -> Result<ElectronicResult, ElectronicError> {
    let r: ElectronicResult =
        serde_json::from_str(input).map_err(|e| err("parse", "json", &e.to_string()))?;
    require(
        r.provenance.program == "PySCF",
        "program",
        "expected PySCF export",
    )?;
    r.descriptors()?;
    Ok(r)
}

#[derive(Deserialize)]
struct XtbOutput {
    #[serde(rename = "total energy")]
    total_energy: f64,
    #[serde(rename = "HOMO-LUMO gap/eV")]
    gap: f64,
    dipole: Option<[f64; 3]>,
    #[serde(rename = "partial charges")]
    charges: Vec<f64>,
    #[serde(rename = "number of molecular orbitals")]
    n_orbitals: usize,
    #[serde(rename = "number of electrons")]
    n_electrons: u32,
    #[serde(rename = "number of unpaired electrons")]
    n_unpaired: u32,
    #[serde(rename = "orbital energies/eV")]
    energies: Vec<f64>,
    #[serde(rename = "fractional occupation")]
    occupations: Vec<f64>,
    method: String,
    #[serde(rename = "xtb version")]
    version: String,
}

/// Complement native JSON with explicit molecular identity and process evidence.
/// The caller must bind these files to one run/geometry (the campaign saves hashes).
/// xTB JSON alone does not establish successful convergence or atom identity.
pub struct XtbArtifacts<'a> {
    pub json: &'a str,
    pub stdout: &'a str,
    pub stderr: &'a str,
    pub exit_code: i32,
    pub wbo: Option<&'a str>,
}

pub fn parse_xtb_6_4(
    files: XtbArtifacts<'_>,
    provenance: CalculationProvenance,
    atomic_numbers: Vec<u8>,
    atom_labels: Vec<String>,
) -> Result<ElectronicResult, ElectronicError> {
    let XtbArtifacts {
        json: input,
        stdout,
        stderr,
        exit_code,
        wbo,
    } = files;
    if exit_code != 0
        || !stdout.contains("convergence criteria satisfied")
        || !stderr.contains("normal termination of xtb")
        || stdout.contains("FAILED TO CONVERGE")
        || stderr.contains("abnormal termination")
    {
        return Err(err(
            "not_converged",
            "xtb_run",
            "successful process, SCC convergence and normal termination are required",
        ));
    }
    let x: XtbOutput =
        serde_json::from_str(input).map_err(|e| err("parse", "xtb_json", &e.to_string()))?;
    require(
        x.version.starts_with("6.4.0") && provenance.version == x.version,
        "version",
        "only verified native xTB 6.4.0 schema supported; metadata must match",
    )?;
    require(
        x.method == "GFN2-xTB" && provenance.method == x.method && provenance.program == "xTB",
        "method",
        "only verified native GFN2-xTB output supported",
    )?;
    require(
        x.n_unpaired.checked_add(1) == Some(provenance.multiplicity),
        "multiplicity",
        "xTB unpaired count disagrees with explicit multiplicity",
    )?;
    require(
        x.energies.len() == x.n_orbitals,
        "orbitals",
        "reported orbital count disagrees with array",
    )?;
    let bond_orders = wbo
        .map(|text| parse_xtb_wbo(text, atomic_numbers.len()))
        .transpose()?;
    // Preserve the separate native total/orbital units and values.
    let result=ElectronicResult {schema_version:1,provenance,converged:true,atomic_numbers,atom_labels,
        represented_electrons:x.n_electrons,orbital_representation:if x.n_unpaired==0 {OrbitalRepresentation::RestrictedClosedShell} else {OrbitalRepresentation::SpinUnresolved},
        energy_unit:EnergyUnit::Hartree,orbital_energy_unit:EnergyUnit::ElectronVolt,total_energy:x.total_energy,
        orbitals:vec![Orbitals{channel:SpinChannel::Spatial,energies:x.energies,occupations:x.occupations}],
        charges:vec![AtomicCharges{scheme:ChargeScheme::Gfn2XtbAtomic,values_e:x.charges}],
        dipole:x.dipole.map(|v|Dipole{vector:v,unit:DipoleUnit::AtomicUnit,origin_angstrom:[0.;3],convention:"total nuclear-minus-electronic including GFN2 atomic multipoles; source Cartesian frame".into()}),
        polarizability:None,electrostatic_potential:None,bond_orders,spin_squared:None,reported_gap_ev:Some(x.gap)};
    result.descriptors()?;
    Ok(result)
}

/// xTB WBO sidecar uses one-based indices. Missing printed pairs remain missing.
pub fn parse_xtb_wbo(input: &str, n_atoms: usize) -> Result<BondOrders, ElectronicError> {
    let mut entries = Vec::new();
    let mut seen = std::collections::BTreeSet::new();
    for (line_number, line) in input.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let mut fields = line.split_whitespace();
        let tokens = (fields.next(), fields.next(), fields.next(), fields.next());
        let (Some(a), Some(b), Some(value), None) = tokens else {
            return Err(err(
                "parse",
                "wbo",
                &format!(
                    "line {}: expected two indices and one order",
                    line_number + 1
                ),
            ));
        };
        let a = a
            .parse::<usize>()
            .map_err(|_| err("parse", "wbo", "invalid atom index"))?;
        let b = b
            .parse::<usize>()
            .map_err(|_| err("parse", "wbo", "invalid atom index"))?;
        let value = value
            .parse::<f64>()
            .map_err(|_| err("parse", "wbo", "invalid bond order"))?;
        require(
            a > 0
                && b > 0
                && a <= n_atoms
                && b <= n_atoms
                && a != b
                && value.is_finite()
                && seen.insert((a.min(b), a.max(b))),
            "wbo",
            "invalid or duplicate mapped pair",
        )?;
        entries.push(BondOrder {
            atoms: [a - 1, b - 1],
            value,
        });
    }
    entries.sort_by_key(|e| (e.atoms[0].min(e.atoms[1]), e.atoms[0].max(e.atoms[1])));
    Ok(BondOrders {
        scheme: BondOrderScheme::Wiberg,
        entries,
        reporting_policy: "native xTB printed pairs only; omitted pairs are not zero".into(),
    })
}

use super::*;
use std::collections::BTreeSet;
use std::fmt;

#[derive(Clone, Debug, Serialize, PartialEq, Eq)]
pub struct ElectronicError {
    pub code: String,
    pub field: String,
    pub message: String,
}
impl fmt::Display for ElectronicError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} at {}: {}", self.code, self.field, self.message)
    }
}
impl std::error::Error for ElectronicError {}
pub(crate) fn err(code: &str, field: &str, message: &str) -> ElectronicError {
    ElectronicError {
        code: code.into(),
        field: field.into(),
        message: message.into(),
    }
}
pub(crate) fn require(ok: bool, field: &str, message: &str) -> Result<(), ElectronicError> {
    if ok {
        Ok(())
    } else {
        Err(err("invalid_result", field, message))
    }
}

/// Validation checks reporting consistency, not physical accuracy of a Hamiltonian.
pub fn validate(r: &ElectronicResult) -> Result<(), ElectronicError> {
    require(
        r.schema_version == 1,
        "schema_version",
        "only version 1 is supported",
    )?;
    if !r.converged {
        return Err(err(
            "not_converged",
            "converged",
            "failed electronic calculation",
        ));
    }
    let p = &r.provenance;
    for (name, s) in [
        ("program", &p.program),
        ("version", &p.version),
        ("method", &p.method),
        ("basis", &p.basis),
        ("ecp", &p.ecp),
        ("dispersion", &p.dispersion),
        ("solvent", &p.solvent),
        ("molecular_identity", &p.molecular_identity),
        ("source", &p.source),
    ] {
        require(
            !s.trim().is_empty(),
            name,
            "explicit provenance is required (use 'none' where applicable)",
        )?;
    }
    require(
        p.geometry_sha256.len() == 64 && p.geometry_sha256.bytes().all(|x| x.is_ascii_hexdigit()),
        "geometry_sha256",
        "expected SHA256 hex digest",
    )?;
    require(
        p.multiplicity > 0,
        "multiplicity",
        "must be explicit and positive",
    )?;
    let n = r.atomic_numbers.len();
    require(
        n > 0 && n == r.atom_labels.len(),
        "atoms",
        "atom and label lengths disagree or empty geometry",
    )?;
    require(
        r.atomic_numbers.iter().all(|&z| z > 0 && z <= 118),
        "atomic_numbers",
        "invalid atomic number",
    )?;
    require(
        r.atom_labels.iter().all(|s| !s.trim().is_empty())
            && r.atom_labels.iter().collect::<BTreeSet<_>>().len() == n,
        "atom_labels",
        "labels must be nonempty and unique",
    )?;
    let full_electrons =
        r.atomic_numbers.iter().map(|&z| i64::from(z)).sum::<i64>() - i64::from(p.formal_charge);
    let spin = i64::from(p.multiplicity) - 1;
    require(
        full_electrons >= spin && (full_electrons - spin) % 2 == 0,
        "multiplicity",
        "charge/electron count and multiplicity have incompatible parity",
    )?;
    require(
        i64::from(r.represented_electrons) >= spin
            && i64::from(r.represented_electrons) <= full_electrons
            && (i64::from(r.represented_electrons) - spin) % 2 == 0,
        "represented_electrons",
        "incompatible effective electron count",
    )?;
    require(
        r.total_energy.is_finite() && r.energy_unit.to_ev(r.total_energy).is_finite(),
        "total_energy",
        "energy/conversion must be finite",
    )?;
    let channels: Vec<_> = r.orbitals.iter().map(|x| x.channel).collect();
    let allowed = match r.orbital_representation {
        OrbitalRepresentation::RestrictedClosedShell => {
            p.multiplicity == 1 && channels == [SpinChannel::Spatial]
        }
        OrbitalRepresentation::SpinUnresolved => channels == [SpinChannel::Spatial],
        OrbitalRepresentation::Unrestricted => channels == [SpinChannel::Alpha, SpinChannel::Beta],
    };
    require(
        allowed,
        "orbitals",
        "channel order must match representation and multiplicity",
    )?;
    let mut electrons = Vec::new();
    for o in &r.orbitals {
        require(
            !o.energies.is_empty() && o.energies.len() == o.occupations.len(),
            "orbitals",
            "energy/occupation lengths disagree or are empty",
        )?;
        let cap = if o.channel == SpinChannel::Spatial {
            2.
        } else {
            1.
        };
        require(
            o.energies
                .iter()
                .all(|&e| e.is_finite() && r.orbital_energy_unit.to_ev(e).is_finite()),
            "orbitals.energies",
            "energies/conversions must be finite",
        )?;
        require(
            o.occupations
                .iter()
                .all(|&x| x.is_finite() && (0.0..=cap).contains(&x)),
            "orbitals.occupations",
            "occupation outside the spin-channel capacity",
        )?;
        electrons.push(o.occupations.iter().sum::<f64>());
        if r.orbital_representation == OrbitalRepresentation::RestrictedClosedShell {
            require(
                !o.occupations.iter().any(|x| (x - 1.).abs() < 1e-6),
                "occupations",
                "restricted closed shell cannot contain singly occupied orbitals",
            )?;
        }
    }
    require(
        (electrons.iter().sum::<f64>() - f64::from(r.represented_electrons)).abs() <= 1e-5,
        "orbitals.occupations",
        "occupation sum disagrees with represented electrons",
    )?;
    if r.orbital_representation == OrbitalRepresentation::Unrestricted {
        require(
            (electrons[0] - electrons[1] - spin as f64).abs() <= 1e-5,
            "orbitals.occupations",
            "alpha minus beta count disagrees with multiplicity",
        )?;
    }
    let mut schemes = BTreeSet::new();
    for charges in &r.charges {
        require(
            schemes.insert(format!("{:?}", charges.scheme)),
            "charges.scheme",
            "duplicate charge scheme",
        )?;
        require(
            charges.values_e.len() == n && charges.values_e.iter().all(|x| x.is_finite()),
            "charges.values_e",
            "atomic charges must cover each mapped atom",
        )?;
        require(
            (charges.values_e.iter().sum::<f64>() - f64::from(p.formal_charge)).abs()
                <= 1e-6 * (n as f64).max(1.),
            "charges.values_e",
            "partial charges do not sum to formal charge within printed-value tolerance",
        )?;
    }
    if let Some(d) = &r.dipole {
        require(
            d.vector
                .iter()
                .chain(d.origin_angstrom.iter())
                .all(|x| x.is_finite())
                && !d.convention.trim().is_empty(),
            "dipole",
            "finite vector/origin and declared convention required",
        )?;
        require(
            d.vector
                .iter()
                .fold(0.0_f64, |a, x| a.hypot(*x))
                .is_finite(),
            "dipole",
            "dipole norm overflow",
        )?;
    }
    if let Some(a) = &r.polarizability {
        require(
            a.tensor.iter().flatten().all(|x| x.is_finite()) && !a.calculation.trim().is_empty(),
            "polarizability",
            "finite tensor and calculation provenance required",
        )?;
        let scale = a
            .tensor
            .iter()
            .flatten()
            .fold(1.0_f64, |m, x| m.max(x.abs()));
        for i in 0..3 {
            for j in 0..3 {
                require(
                    (a.tensor[i][j] - a.tensor[j][i]).abs() <= 1e-6 * scale,
                    "polarizability",
                    "static response tensor must be symmetric within numerical tolerance",
                )?;
            }
        }
    }
    if let Some(e) = &r.electrostatic_potential {
        require(
            !e.values_hartree_per_e.is_empty()
                && e.values_hartree_per_e.len() == e.points_angstrom.len()
                && e.values_hartree_per_e
                    .iter()
                    .chain(e.points_angstrom.iter().flatten())
                    .all(|v| v.is_finite())
                && !e.sampling_definition.trim().is_empty(),
            "electrostatic_potential",
            "mapped finite values and sampling definition required",
        )?;
    }
    if let Some(b) = &r.bond_orders {
        let mut seen = BTreeSet::new();
        require(
            !b.reporting_policy.trim().is_empty(),
            "bond_orders",
            "reporting policy is required",
        )?;
        for entry in &b.entries {
            let [a, b] = entry.atoms;
            require(
                a < n
                    && b < n
                    && a != b
                    && entry.value.is_finite()
                    && seen.insert((a.min(b), a.max(b))),
                "bond_orders.entries",
                "invalid atom mapping, nonfinite value or duplicate edge",
            )?;
        }
    }
    require(
        r.spin_squared.is_none_or(|s| s.is_finite() && s >= 0.),
        "spin_squared",
        "must be finite and nonnegative",
    )?;
    require(
        r.reported_gap_ev.is_none_or(|g| g.is_finite()),
        "reported_gap_ev",
        "must be finite when present",
    )?;
    Ok(())
}

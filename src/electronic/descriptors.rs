use super::*;

#[derive(Clone, Debug, Serialize)]
pub struct FrontierOrbitals {
    pub channel: SpinChannel,
    pub homo_ev: Option<f64>,
    pub lumo_ev: Option<f64>,
    pub gap_ev: Option<f64>,
    pub highest_singly_occupied_ev: Option<f64>,
    pub unavailable_reason: Option<String>,
}

#[derive(Clone, Debug, Serialize)]
pub struct ElectronicDescriptors {
    pub frontier: Vec<FrontierOrbitals>,
    pub dipole_debye: Option<[f64; 3]>,
    pub dipole_magnitude_debye: Option<f64>,
    pub isotropic_polarizability_angstrom3: Option<f64>,
    pub anisotropy_polarizability_angstrom3: Option<f64>,
    pub esp_min_hartree_per_e: Option<f64>,
    pub esp_max_hartree_per_e: Option<f64>,
    pub esp_mean_hartree_per_e: Option<f64>,
    pub warnings: Vec<String>,
}

impl ElectronicResult {
    pub fn descriptors(&self) -> Result<ElectronicDescriptors, ElectronicError> {
        validate(self)?;
        let mut frontier = Vec::new();
        let mut warnings = Vec::new();
        for o in &self.orbitals {
            let fractional = o.occupations.iter().any(|x| (x - x.round()).abs() > 1e-6);
            let incompatible_closed = self.orbital_representation
                == OrbitalRepresentation::RestrictedClosedShell
                && o.occupations.iter().any(|x| (x - 1.).abs() < 1e-6);
            if incompatible_closed {
                return Err(validation::err(
                    "invalid_result",
                    "occupations",
                    "restricted closed shell contains singly occupied orbitals",
                ));
            }
            let mut f = FrontierOrbitals {
                channel: o.channel,
                homo_ev: None,
                lumo_ev: None,
                gap_ev: None,
                highest_singly_occupied_ev: None,
                unavailable_reason: None,
            };
            if fractional {
                f.unavailable_reason = Some(
                    "fractional occupations: no integer occupied/empty frontier assigned".into(),
                );
            } else {
                for (&e, &occ) in o.energies.iter().zip(&o.occupations) {
                    let e = self.orbital_energy_unit.to_ev(e);
                    if occ > 1e-6 {
                        f.homo_ev = Some(f.homo_ev.map_or(e, |v| v.max(e)));
                    } else {
                        f.lumo_ev = Some(f.lumo_ev.map_or(e, |v| v.min(e)));
                    }
                    if o.channel == SpinChannel::Spatial && (occ - 1.).abs() < 1e-6 {
                        f.highest_singly_occupied_ev =
                            Some(f.highest_singly_occupied_ev.map_or(e, |v| v.max(e)));
                    }
                }
                f.gap_ev = f.homo_ev.zip(f.lumo_ev).map(|(h, l)| l - h);
                validation::require(
                    f.gap_ev.is_none_or(f64::is_finite),
                    "orbital_gap",
                    "energy subtraction overflow",
                )?;
                if f.gap_ev.is_some_and(|g| g < 0.) {
                    warnings.push("non-Aufbau occupation: orbital gap is negative".into());
                }
                if f.homo_ev.is_none() || f.lumo_ev.is_none() {
                    f.unavailable_reason =
                        Some("missing occupied or empty orbitals in reported basis".into());
                }
            }
            frontier.push(f);
        }
        if self.orbital_representation == OrbitalRepresentation::SpinUnresolved {
            warnings
                .push("spatial occupations supplied without spin-resolved orbital energies".into());
        }
        if self.provenance.formal_charge != 0 && self.dipole.is_some() {
            warnings.push("charged-system dipole depends on the declared coordinate origin".into());
        }
        let dipole = self.dipole.as_ref().map(|d| {
            d.vector.map(|v| {
                v * match d.unit {
                    DipoleUnit::AtomicUnit => ATOMIC_DIPOLE_TO_DEBYE,
                    DipoleUnit::Debye => 1.,
                }
            })
        });
        let norm = dipole.map(|v| v.into_iter().fold(0.0_f64, |a, x| a.hypot(x)));
        let polar = self.polarizability.as_ref().map(|p| {
            let factor = match p.unit {
                PolarizabilityUnit::AtomicUnit => BOHR_TO_ANGSTROM.powi(3),
                PolarizabilityUnit::AngstromCubed => 1.,
            };
            let mean = (0..3).map(|i| p.tensor[i][i] / 3.).sum::<f64>();
            let mut norm = 0.;
            for (i, row) in p.tensor.iter().enumerate() {
                for (j, &value) in row.iter().enumerate() {
                    norm += (value - if i == j { mean } else { 0. }).powi(2);
                }
            }
            (mean * factor, (1.5 * norm).sqrt() * factor)
        });
        let esp = self.electrostatic_potential.as_ref().map(|e| {
            let v = &e.values_hartree_per_e;
            (
                v.iter().copied().fold(f64::INFINITY, f64::min),
                v.iter().copied().fold(f64::NEG_INFINITY, f64::max),
                v.iter().map(|x| x / v.len() as f64).sum::<f64>(),
            )
        });
        if let (Some(raw), Some(derived)) = (
            self.reported_gap_ev,
            frontier.first().and_then(|f| f.gap_ev),
        ) {
            if self.orbital_representation == OrbitalRepresentation::RestrictedClosedShell
                && (raw - derived).abs() > 1e-5
            {
                return Err(validation::err(
                    "inconsistent_gap",
                    "reported_gap_ev",
                    "reported gap disagrees with orbital-derived gap",
                ));
            }
        }
        for value in [
            norm,
            polar.map(|p| p.0),
            polar.map(|p| p.1),
            esp.map(|p| p.2),
        ]
        .into_iter()
        .flatten()
        {
            validation::require(
                value.is_finite(),
                "derived_descriptor",
                "arithmetic overflow",
            )?;
        }
        Ok(ElectronicDescriptors {
            frontier,
            dipole_debye: dipole,
            dipole_magnitude_debye: norm,
            isotropic_polarizability_angstrom3: polar.map(|p| p.0),
            anisotropy_polarizability_angstrom3: polar.map(|p| p.1),
            esp_min_hartree_per_e: esp.map(|p| p.0),
            esp_max_hartree_per_e: esp.map(|p| p.1),
            esp_mean_hartree_per_e: esp.map(|p| p.2),
            warnings,
        })
    }

    /// No charge-scheme substitution. Missing scheme/atom returns None.
    pub fn atomic_charge(
        &self,
        atom: usize,
        scheme: ChargeScheme,
    ) -> Result<Option<f64>, ElectronicError> {
        validate(self)?;
        Ok(self
            .charges
            .iter()
            .find(|c| c.scheme == scheme)
            .and_then(|c| c.values_e.get(atom))
            .copied())
    }
}

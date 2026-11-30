//! Complete-case descriptive ensembles; state membership must be established by
//! the caller. Stoichiometries, atom mappings and electronic methods cannot mix.
use super::*;
use crate::ensemble::{EnergyKind, EnergyMetadata, EnergyUnit, Population};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum FeatureWeighting {
    None,
    Supplied {
        weights: Vec<f64>,
        provenance: String,
    },
    /// Explicit approximation using electronic energies, never solution free energies.
    ElectronicBoltzmann {
        temperature_k: f64,
        assumptions: String,
    },
}
#[derive(Clone, Debug, Serialize)]
pub struct FeatureStatistics {
    pub unit: String,
    pub total_count: usize,
    pub successful_count: usize,
    pub mean: Option<f64>,
    pub minimum: Option<f64>,
    pub maximum: Option<f64>,
    pub standard_deviation: Option<f64>,
    pub range: Option<f64>,
    pub weighted_mean: Option<f64>,
}
#[derive(Clone, Debug, Serialize)]
pub struct FeatureEnsemble {
    pub identity: String,
    pub structural_correspondence: String,
    pub geometry_sha256: Vec<String>,
    pub population: Option<Population>,
    pub statistics: BTreeMap<String, FeatureStatistics>,
}
fn method(row: &FeatureRow) -> Result<serde_json::Value, String> {
    let Some(e) = &row.electronic_result else {
        return Ok(serde_json::Value::Null);
    };
    let mut provenance = serde_json::to_value(&e.provenance).map_err(|e| e.to_string())?;
    if let Some(p) = provenance.as_object_mut() {
        p.remove("source");
        p.remove("geometry_sha256");
    }
    Ok(
        serde_json::json!({"provenance":provenance,"atoms":e.atomic_numbers,"labels":e.atom_labels,
        "energy_unit":e.energy_unit,"orbital_unit":e.orbital_energy_unit,"orbitals":e.orbital_representation,
        "charge_schemes":e.charges.iter().map(|c|c.scheme).collect::<Vec<_>>() }),
    )
}
pub fn aggregate_features(
    rows: &[FeatureRow],
    structural_correspondence: &str,
    weighting: &FeatureWeighting,
) -> Result<FeatureEnsemble, String> {
    let first = rows.first().ok_or("cannot aggregate empty ensemble")?;
    if structural_correspondence.trim().is_empty() {
        return Err(
            "explicit verified structure/stereochemistry correspondence is required".into(),
        );
    }
    let signature = method(first)?;
    for row in rows {
        if row.identity != first.identity
            || row.selected_atom_indices != first.selected_atom_indices
            || row.config != first.config
            || method(row)? != signature
            || serde_json::to_value(&row.definition).map_err(|e| e.to_string())?
                != serde_json::to_value(&first.definition).map_err(|e| e.to_string())?
        {
            return Err(
                "ensemble species, atom policy, frame convention or electronic methods differ"
                    .into(),
            );
        }
    }
    let population = match weighting {
        FeatureWeighting::None => None,
        FeatureWeighting::Supplied {
            weights,
            provenance,
        } => {
            if weights.len() != rows.len() {
                return Err("weights must include all conformers".into());
            }
            Some(Population::supplied(weights, provenance)?)
        }
        FeatureWeighting::ElectronicBoltzmann {
            temperature_k,
            assumptions,
        } => {
            let model = signature.to_string();
            let energies = rows
                .iter()
                .map(|row| {
                    let e = row
                        .electronic_result
                        .as_ref()
                        .ok_or("electronic energies unavailable")?;
                    Ok(EnergyMetadata {
                        value: e.total_energy,
                        unit: match e.energy_unit {
                            electronic::EnergyUnit::Hartree => EnergyUnit::Hartree,
                            electronic::EnergyUnit::ElectronVolt => EnergyUnit::ElectronVolt,
                        },
                        kind: EnergyKind::Electronic,
                        model: model.clone(),
                        provenance: format!(
                            "{}; geometry sha256 {}",
                            e.provenance.source, row.geometry_sha256
                        ),
                        temperature_k: None,
                        degeneracy: 1,
                    })
                })
                .collect::<Result<Vec<_>, String>>()?;
            Some(Population::boltzmann(
                &energies,
                *temperature_k,
                assumptions,
            )?)
        }
    };
    let keys: std::collections::BTreeSet<_> = rows.iter().flat_map(|r| r.features.keys()).collect();
    let mut statistics = BTreeMap::new();
    for key in keys {
        let reference = rows
            .iter()
            .find_map(|r| r.features.get(key))
            .ok_or("missing feature")?;
        let mut values = Vec::new();
        for row in rows {
            if let Some(f) = row.features.get(key) {
                if f.unit != reference.unit || f.source != reference.source {
                    return Err("incompatible feature definitions/units".into());
                }
                if let Some(v) = f.value {
                    if !v.is_finite() {
                        return Err("nonfinite feature".into());
                    }
                    values.push(v);
                }
            }
        }
        let mut s = FeatureStatistics {
            unit: reference.unit.clone(),
            total_count: rows.len(),
            successful_count: values.len(),
            mean: None,
            minimum: None,
            maximum: None,
            standard_deviation: None,
            range: None,
            weighted_mean: None,
        };
        if values.len() == rows.len() {
            let n = values.len() as f64;
            let mean = values.iter().map(|v| v / n).sum::<f64>();
            let min = values.iter().copied().fold(f64::INFINITY, f64::min);
            let max = values.iter().copied().fold(f64::NEG_INFINITY, f64::max);
            s.mean = Some(mean);
            s.minimum = Some(min);
            s.maximum = Some(max);
            s.range = Some(max - min);
            s.standard_deviation = Some(
                values
                    .iter()
                    .fold(0f64, |v, x| v.hypot((x - mean) / n.sqrt())),
            );
            s.weighted_mean = population
                .as_ref()
                .map(|p| values.iter().zip(p.weights()).map(|(v, w)| v * w).sum());
            if [s.mean, s.range, s.standard_deviation, s.weighted_mean]
                .into_iter()
                .flatten()
                .any(|v| !v.is_finite())
            {
                return Err("ensemble arithmetic overflow".into());
            }
        }
        statistics.insert(key.clone(), s);
    }
    Ok(FeatureEnsemble {
        identity: first.identity.clone(),
        structural_correspondence: structural_correspondence.into(),
        geometry_sha256: rows.iter().map(|r| r.geometry_sha256.clone()).collect(),
        population,
        statistics,
    })
}

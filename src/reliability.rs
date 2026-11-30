//! Training-only applicability diagnostics for arbitrary ordered feature panels.
//! These distances are warnings, not calibrated probabilities or error bounds.
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DomainPoint {
    pub identity: String,
    pub family: String,
    pub values: Vec<f64>,
}
#[derive(Clone, Debug, Serialize)]
pub struct FeatureDomainModel {
    feature_names: Vec<String>,
    identities: Vec<String>,
    families: BTreeSet<String>,
    means: Vec<f64>,
    scales: Vec<f64>,
    minima: Vec<f64>,
    maxima: Vec<f64>,
    standardized_training: Vec<Vec<f64>>,
    covariance_inverse: Vec<Vec<f64>>,
    shrinkage: f64,
    quantile: f64,
    neighbor_threshold: f64,
    mahalanobis_threshold: f64,
}
#[derive(Clone, Debug, Serialize)]
pub struct DomainAssessment {
    pub nearest_identity: String,
    pub nearest_standardized_distance: f64,
    pub mahalanobis_distance: f64,
    pub regularized_leverage_proxy: f64,
    pub range_violations: Vec<String>,
    pub novel_family: bool,
    pub neighbor_warning: bool,
    pub mahalanobis_warning: bool,
    pub numerical_abstention: bool,
    pub warnings: Vec<String>,
}
fn quantile(mut x: Vec<f64>, q: f64) -> f64 {
    x.sort_by(f64::total_cmp);
    let t = q * (x.len() - 1) as f64;
    let i = t.floor() as usize;
    let j = t.ceil() as usize;
    x[i] + (x[j] - x[i]) * (t - i as f64)
}
fn distance(a: &[f64], b: &[f64]) -> f64 {
    a.iter().zip(b).fold(0., |s, (x, y)| s.hypot(x - y))
}
fn quadratic(x: &[f64], inverse: &[Vec<f64>]) -> f64 {
    let value = x
        .iter()
        .enumerate()
        .map(|(i, a)| a * inverse[i].iter().zip(x).map(|(b, c)| b * c).sum::<f64>())
        .sum::<f64>();
    if value.is_finite() {
        value.max(0.)
    } else {
        f64::NAN
    }
}

impl FeatureDomainModel {
    /// Repeated observations cannot artificially densify the ligand domain.
    /// Repeated identities must have exactly identical features and family.
    pub fn fit(
        feature_names: Vec<String>,
        points: &[DomainPoint],
        shrinkage: f64,
        quantile_level: f64,
    ) -> Result<Self, String> {
        let p = feature_names.len();
        if p == 0
            || feature_names.iter().any(|n| n.trim().is_empty())
            || feature_names.iter().collect::<BTreeSet<_>>().len() != p
        {
            return Err("feature names must be nonempty and unique".into());
        }
        if !shrinkage.is_finite()
            || shrinkage <= 0.
            || shrinkage > 1.
            || !quantile_level.is_finite()
            || !(0.0..=1.).contains(&quantile_level)
        {
            return Err("shrinkage must be (0,1] and quantile [0,1]".into());
        }
        let mut unique = BTreeMap::<&str, &DomainPoint>::new();
        for row in points {
            if row.identity.trim().is_empty()
                || row.family.trim().is_empty()
                || row.values.len() != p
                || row.values.iter().any(|x| !x.is_finite())
            {
                return Err("invalid training identity/family/features; missing values require an explicit upstream policy".into());
            }
            if let Some(prior) = unique.insert(&row.identity, row) {
                if row.family != prior.family || row.values != prior.values {
                    return Err("one identity has conflicting domain features/family".into());
                }
            }
        }
        let n = unique.len();
        if n < 2 {
            return Err("domain calibration needs at least two distinct identities".into());
        }
        let rows: Vec<_> = unique.values().collect();
        let means: Vec<_> = (0..p)
            .map(|j| rows.iter().map(|r| r.values[j] / n as f64).sum::<f64>())
            .collect();
        let scales: Vec<_> = (0..p)
            .map(|j| {
                let s = rows
                    .iter()
                    .map(|r| ((r.values[j] - means[j]) / (n as f64).sqrt()).powi(2))
                    .sum::<f64>()
                    .sqrt();
                if s == 0. { 1. } else { s }
            })
            .collect();
        let minima = (0..p)
            .map(|j| {
                rows.iter()
                    .map(|r| r.values[j])
                    .fold(f64::INFINITY, f64::min)
            })
            .collect();
        let maxima = (0..p)
            .map(|j| {
                rows.iter()
                    .map(|r| r.values[j])
                    .fold(f64::NEG_INFINITY, f64::max)
            })
            .collect();
        let standardized_training: Vec<Vec<_>> = rows
            .iter()
            .map(|r| {
                (0..p)
                    .map(|j| (r.values[j] - means[j]) / scales[j])
                    .collect()
            })
            .collect();
        if means
            .iter()
            .chain(&scales)
            .chain(standardized_training.iter().flatten())
            .any(|x| !x.is_finite())
        {
            return Err("training standardization overflow".into());
        }
        let mut covariance = vec![vec![0.; p]; p];
        for i in 0..p {
            for j in 0..p {
                covariance[i][j] = (1. - shrinkage)
                    * standardized_training
                        .iter()
                        .map(|r| r[i] * r[j] / (n - 1) as f64)
                        .sum::<f64>()
                    + if i == j { shrinkage } else { 0. };
            }
        }
        let covariance_inverse = crate::model::domain::invert_matrix(&covariance)?;
        let nearest: Vec<_> = standardized_training
            .iter()
            .enumerate()
            .map(|(i, a)| {
                standardized_training
                    .iter()
                    .enumerate()
                    .filter(|(j, _)| *j != i)
                    .map(|(_, b)| distance(a, b))
                    .fold(f64::INFINITY, f64::min)
            })
            .collect();
        let radii: Vec<_> = standardized_training
            .iter()
            .map(|r| quadratic(r, &covariance_inverse).sqrt())
            .collect();
        let neighbor_threshold = quantile(nearest, quantile_level);
        let mahalanobis_threshold = quantile(radii, quantile_level);
        if !neighbor_threshold.is_finite() || !mahalanobis_threshold.is_finite() {
            return Err("domain calibration overflow".into());
        }
        Ok(Self {
            feature_names,
            identities: unique.keys().map(|s| s.to_string()).collect(),
            families: rows.iter().map(|r| r.family.clone()).collect(),
            means,
            scales,
            minima,
            maxima,
            standardized_training,
            covariance_inverse,
            shrinkage,
            quantile: quantile_level,
            neighbor_threshold,
            mahalanobis_threshold,
        })
    }
    pub fn assess(&self, values: &[f64], family: &str) -> Result<DomainAssessment, String> {
        if values.len() != self.means.len()
            || values.iter().any(|x| !x.is_finite())
            || family.trim().is_empty()
        {
            return Err("candidate features/family invalid or missing".into());
        }
        let z: Vec<_> = values
            .iter()
            .enumerate()
            .map(|(i, x)| (x - self.means[i]) / self.scales[i])
            .collect();
        let (nearest_index, nearest_standardized_distance) = self
            .standardized_training
            .iter()
            .enumerate()
            .map(|(i, r)| (i, distance(&z, r)))
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .ok_or("empty domain")?;
        let mahalanobis_distance = quadratic(&z, &self.covariance_inverse).sqrt();
        let n = self.identities.len() as f64;
        let regularized_leverage_proxy = 1. / n + mahalanobis_distance.powi(2) / (n - 1.);
        if !nearest_standardized_distance.is_finite()
            || !mahalanobis_distance.is_finite()
            || !regularized_leverage_proxy.is_finite()
        {
            return Err("candidate domain distance overflow".into());
        }
        let range_violations: Vec<_> = values
            .iter()
            .enumerate()
            .filter(|(i, v)| **v < self.minima[*i] || **v > self.maxima[*i])
            .map(|(i, _)| self.feature_names[i].clone())
            .collect();
        let novel_family = !self.families.contains(family);
        let neighbor_warning = nearest_standardized_distance > self.neighbor_threshold;
        let mahalanobis_warning = mahalanobis_distance > self.mahalanobis_threshold;
        let numerical_abstention =
            neighbor_warning || mahalanobis_warning || !range_violations.is_empty();
        let mut warnings = Vec::new();
        if neighbor_warning {
            warnings
                .push("nearest training identity exceeds training-only distance threshold".into());
        }
        if mahalanobis_warning {
            warnings
                .push("regularized multivariate distance exceeds training-only threshold".into());
        }
        if !range_violations.is_empty() {
            warnings.push("descriptor range extrapolation".into());
        }
        if novel_family {
            warnings.push("ligand family absent from training: numerical proximity does not establish chemical support".into());
        }
        Ok(DomainAssessment {
            nearest_identity: self.identities[nearest_index].clone(),
            nearest_standardized_distance,
            mahalanobis_distance,
            regularized_leverage_proxy,
            range_violations,
            novel_family,
            neighbor_warning,
            mahalanobis_warning,
            numerical_abstention,
            warnings,
        })
    }
}

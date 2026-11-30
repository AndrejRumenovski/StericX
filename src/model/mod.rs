//! Feature construction, model training, inference, and evaluation.
//!
//! The layering is deliberate:
//!
//! * `fit` owns the scientific methodology — descriptor selection,
//!   regularized baselines, and validation statistics;
//! * [`dataset`] turns row provenance into a train/frozen partition;
//! * [`training`] composes those two into one reusable entry point,
//!   [`training::train_scientific_model`];
//! * [`evaluation`] scores frozen predictions once targets are revealed;
//! * `regress` evaluates a fitted model at high throughput.
//!
//! Front ends such as the `stericx` command line are expected to handle only
//! I/O and presentation, and to call [`training::train_scientific_model`] and
//! [`evaluation::score_frozen_predictions`] for everything else.

pub mod dataset;
pub(crate) mod domain;
pub mod evaluation;
mod features;
mod fit;
pub mod portable;
mod regress;
pub mod training;

pub use dataset::{ReactionLabel, TrainingSplit, is_supported_split};
pub use domain::{
    ApplicabilityAssessment, DescriptorExceedance, DomainRule, DomainVerdict, NeighborCalibration,
    PredictionIntervalEvaluator, TrainingGeometry, assess_applicability,
    student_t_two_sided_quantile,
};
pub use evaluation::{EvaluationSummary, ScoredPrediction, score_frozen_predictions};
pub use features::{
    DescriptorAggregation, MODEL_FEATURE_COUNT, MODEL_FEATURE_NAMES, expand_features,
};
pub use fit::{
    BaselineReport, BootstrapEnsemble, CoefficientInterval, FeatureDomain, FitOptions,
    ModelMetrics, ScientificFitReport, fit_scientific_model, fit_scientific_model_grouped,
};
pub use portable::{
    CreationMetadata, DatasetDigest, DescriptorSummary, Diagnosis, FeatureSpaceSpec,
    FeatureTransform, InferenceSpec, LEGACY_SCHEMA_VERSION, ModelFormatError, ModelIssue,
    ModelProvenance, ModelSummary, ModelTerm, Optimization, PORTABLE_SCHEMA_VERSION, PortableModel,
    ReactionProvenance, ResponseSpec, Severity, TrainingProvenance, diagnose,
};
pub use regress::RegressXPredictor;
pub use training::{FrozenPrediction, TrainedModel, applicability_status, train_scientific_model};

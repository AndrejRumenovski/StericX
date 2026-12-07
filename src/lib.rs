//! Molecular descriptor and featurization engine.
//!
//! Use `default-features = false` for the production library. The default
//! `research` feature preserves legacy regression, domain and packed reaction
//! APIs for existing callers; those are outside the production descriptor scope.

pub mod coordination;
pub mod electronic;
pub mod featurization;
#[cfg(feature = "research")]
pub mod reliability;
// The shared binary helper also contains a file-hashing entry point unused here.
pub mod density;
#[allow(dead_code)]
mod digest;
pub mod ensemble;
pub mod geometry;
pub mod kinetics;
#[cfg(feature = "research")]
pub mod model;
pub mod profiles;
#[cfg(feature = "profiling")]
pub mod profiling;
#[cfg(feature = "research")]
pub mod storage;

/// Time a function or lexical scope in diagnostic builds only.
///
/// Stage totals use exclusive time, so nested scopes are not double counted.
#[macro_export]
macro_rules! profile_scope {
    ($guard:ident, $stage:literal, $function:literal) => {
        #[cfg(feature = "profiling")]
        let $guard = {
            static SITE: std::sync::OnceLock<usize> = std::sync::OnceLock::new();
            $crate::profiling::Span::enter(&SITE, $stage, $function)
        };
    };
    ($stage:literal, $function:literal) => {
        #[cfg(feature = "profiling")]
        let _stericx_profile_span = {
            static SITE: std::sync::OnceLock<usize> = std::sync::OnceLock::new();
            $crate::profiling::Span::enter(&SITE, $stage, $function)
        };
    };
}

/// End a named diagnostic phase before its enclosing function returns.
/// Use with `profile_scope!(guard_name, "stage", "function")`.
#[macro_export]
macro_rules! profile_end {
    ($guard:ident) => {
        #[cfg(feature = "profiling")]
        drop($guard);
    };
}

pub use geometry::{
    Atom, BuriedVolumeCalculator, BuriedVolumeConfig, BuriedVolumeEnsembleParams,
    BuriedVolumeError, BuriedVolumeParams, Molecule, PyramidalizationCalculator,
    PyramidalizationParams, SterimolCalculator, SterimolParams, bonded_neighbors,
    coordination_center, covalent_radius, parse_coordinate_file,
};
pub use kinetics::{EyringKineticLink, ProductRatio};
#[cfg(feature = "research")]
pub use model::{
    EvaluationSummary, FitOptions, FrozenPrediction, ReactionLabel, RegressXPredictor,
    ScientificFitReport, ScoredPrediction, TrainedModel, TrainingSplit, fit_scientific_model,
    fit_scientific_model_grouped, score_frozen_predictions, train_scientific_model,
};
#[cfg(feature = "research")]
pub use storage::{
    PackedBuriedVolumeRecord, PackedReactionRecord, PackedReactionRecordV2, SigPackHeaderV2,
    SigPackReader, SigPackV2Reader, SigPackV2Writer, SigPackWriter,
};

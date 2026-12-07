//! Command-line surface: the `clap` argument types for every subcommand.

use clap::{Parser, Subcommand, ValueEnum};
use std::path::PathBuf;

#[derive(Debug, Parser)]
#[command(
    name = "stericx",
    version,
    about = "Molecular descriptors and featurization"
)]
pub(crate) struct Cli {
    #[command(subcommand)]
    pub(crate) command: Command,
}

// Parsed argument groups are uneven in size. The enum is constructed once per
// process, so boxing its largest variants would add unnecessary indirection.
#[allow(clippy::large_enum_variant)]
#[derive(Debug, Subcommand)]
pub(crate) enum Command {
    /// Parse reaction metadata and XYZ files into a flat binary matrix.
    #[cfg(feature = "research")]
    Parse {
        /// Reaction CSV produced by the data-preparation pipeline.
        #[arg(long)]
        csv: PathBuf,
        /// Root directory containing ligand XYZ files.
        #[arg(long)]
        xyz_dir: PathBuf,
        /// Destination `.sigpack` matrix.
        #[arg(long)]
        output: PathBuf,
    },
    /// Calculate coordination-aware buried volumes and write `.sigpack` v2.
    #[cfg(feature = "research")]
    BuriedVolume {
        /// Reaction CSV produced by the data-preparation pipeline.
        #[arg(long)]
        csv: PathBuf,
        /// Root directory containing ligand conformer XYZ files.
        #[arg(long)]
        xyz_dir: PathBuf,
        /// Destination version-two `.sigpack` matrix.
        #[arg(long)]
        output: PathBuf,
        /// Optional per-conformer descriptor CSV for validation and audit.
        #[arg(long)]
        per_conformer_output: Option<PathBuf>,
        /// Metal-centred integration sphere radius in ångströms.
        #[arg(long, default_value_t = 3.5)]
        sphere_radius: f32,
        /// Grid density in Å³ per point (Kraken uses 0.01).
        #[arg(long, default_value_t = 0.01)]
        density: f32,
        /// Donor-to-virtual-metal distance in ångströms.
        #[arg(long, default_value_t = 2.1)]
        center_distance: f32,
        /// Bondi radius scale factor used by Morfeus.
        #[arg(long, default_value_t = 1.17)]
        radii_scale: f32,
        /// Fail if the CSV lacks one xTB-derived center per conformer.
        #[arg(long)]
        require_explicit_centers: bool,
    },
    /// Run parallel SIMD regression over a mapped `.sigpack` matrix.
    #[cfg(feature = "research")]
    Predict {
        /// Input `.sigpack` matrix.
        #[arg(long)]
        data: PathBuf,
        /// JSON array of eight weights or object containing a `weights` array.
        #[arg(long)]
        weights: PathBuf,
    },
    /// Fit and freeze an interpretable physical-organic regression model.
    #[cfg(feature = "research")]
    Fit(FitArgs),
    /// Reveal and score previously frozen non-training predictions.
    #[cfg(feature = "research")]
    Evaluate {
        /// Input `.sigpack` matrix containing experimental targets.
        #[arg(long)]
        data: PathBuf,
        /// Row-aligned split/provenance CSV used during fitting.
        #[arg(long)]
        metadata: PathBuf,
        /// Frozen model JSON produced by `stericx fit`.
        #[arg(long)]
        model: PathBuf,
        /// Frozen prediction CSV produced by `stericx fit`.
        #[arg(long)]
        predictions: PathBuf,
        /// Destination scored evaluation JSON.
        #[arg(long)]
        output: PathBuf,
    },
    /// Inspect and validate saved model documents.
    #[cfg(feature = "research")]
    Model {
        #[command(subcommand)]
        action: ModelCommand,
    },
    /// Calculate an Eyring rate and enantiomeric product distribution.
    Simulate {
        /// ΔΔG‡ in kcal/mol.
        #[arg(long, allow_hyphen_values = true)]
        ddg: f32,
        /// Temperature in kelvin.
        #[arg(long)]
        temp: f32,
    },
    /// Compute Sterimol and buried-volume descriptors for one or more ligand files.
    ///
    /// Auto-detects the phosphine donor and its substituents straight from the
    /// geometry — no reaction CSV and no manual atom indices. Accepts `.xyz`
    /// (one geometry) and `.sdf`/`.mol` (one or more conformers); a multi-model
    /// file is treated as a conformer ensemble and reported as Kraken's tables
    /// do, including the `max_delta_qvbur_min` headline descriptor.
    Descriptors {
        /// Ligand coordinate files (`.xyz`, `.sdf`, `.mol`). Globs are expanded by the shell.
        #[arg(required = true, value_name = "FILE")]
        inputs: Vec<PathBuf>,
        /// Donor element to locate (defaults to phosphorus).
        #[arg(long, default_value = "P")]
        donor_element: String,
        /// Explicit zero-based donor atom index, overriding auto-detection.
        #[arg(long)]
        donor_index: Option<usize>,
        /// Explicit zero-based bonded reference atom for the Sterimol bond axis.
        /// Required when the nearest heavy-bond axis is ambiguous.
        #[arg(long)]
        reference_index: Option<usize>,
        /// Sterimol axis: `bond` (donor→substituent) or `coordination`
        /// (metal→donor along the lone pair, the Kraken/ligand convention).
        #[arg(long, value_enum, default_value_t = SterimolAxis::Bond)]
        sterimol_axis: SterimolAxis,
        /// Output format.
        #[arg(long, value_enum, default_value_t = DescriptorFormat::Text)]
        format: DescriptorFormat,
        /// Metal-centred integration sphere radius in ångströms.
        #[arg(long, default_value_t = 3.5)]
        sphere_radius: f32,
        /// Grid density in Å³ per point.
        #[arg(long, default_value_t = 0.01)]
        density: f32,
        /// Donor-to-virtual-metal distance in ångströms (Kraken convention = 2.28).
        #[arg(long, default_value_t = 2.28)]
        center_distance: f32,
        /// Bondi radius scale factor used by Morfeus.
        #[arg(long, default_value_t = 1.17)]
        radii_scale: f32,
    },
    /// Rank a ligand library by steric similarity to a query ligand.
    ///
    /// Featurizes the query, then ranks every library member by Euclidean
    /// distance in *standardized* descriptor space (each descriptor z-scored
    /// against the library, so Å-scale and percent-scale features count
    /// comparably). Constraints narrow the field before ranking, so questions
    /// like "a less bulky ligand of similar shape" or "%Vbur between 30 and 35
    /// with B5 under 7 Å" are one command. The ranking is steric similarity,
    /// not a prediction of reactivity.
    Search(SearchArgs),
    /// Rank a ligand library with a fitted reaction model.
    ///
    /// Reports predicted performance, a marginal-coefficient envelope from the
    /// model's bootstrap coefficient intervals, and an applicability-domain
    /// warning for every ligand that falls outside the range the model was
    /// trained on. The model decides what the library must supply: a model that
    /// selected an electronic term (`nbo_charge`, `ir_frequency`, or an
    /// interaction) cannot be screened from geometry alone, and `screen` says so
    /// rather than guessing the missing quantity.
    #[cfg(feature = "research")]
    Screen(ScreenArgs),
    /// Compare two or more ligands side by side.
    ///
    /// Prints every descriptor for each ligand, the spread across them, and —
    /// with `--database` — that spread in library standard deviations plus a
    /// standardized pairwise distance. The σ view is what makes a raw difference
    /// interpretable: 0.5 Å of B5 is small in a library spanning 4 Å and large in
    /// one spanning 0.6 Å.
    Compare {
        /// Ligand geometries to compare (two or more).
        #[arg(required = true, value_name = "FILE")]
        inputs: Vec<PathBuf>,
        /// Database supplying the scale for σ columns and distances.
        #[arg(long = "database", visible_alias = "library", value_name = "DB|DIR")]
        database: Option<PathBuf>,
        /// Donor element to locate (defaults to phosphorus).
        #[arg(long, default_value = "P")]
        donor_element: String,
        /// Sterimol axis.
        #[arg(long, value_enum, default_value_t = SterimolAxis::Bond)]
        sterimol_axis: SterimolAxis,
        /// Output format.
        #[arg(long, value_enum, default_value_t = DescriptorFormat::Text)]
        format: DescriptorFormat,
        /// Metal-centred integration sphere radius in ångströms.
        #[arg(long, default_value_t = 3.5)]
        sphere_radius: f32,
        /// Grid density in Å³ per point.
        #[arg(long, default_value_t = 0.01)]
        density: f32,
        /// Donor-to-virtual-metal distance in ångströms.
        #[arg(long, default_value_t = 2.28)]
        center_distance: f32,
        /// Bondi radius scale factor used by Morfeus.
        #[arg(long, default_value_t = 1.17)]
        radii_scale: f32,
    },
    /// Build and inspect precomputed ligand descriptor databases.
    Db {
        #[command(subcommand)]
        action: DbCommand,
    },
}

/// Which path component becomes a database row's ligand label.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
pub(crate) enum DbLabel {
    /// The file stem, e.g. `49973.sdf` becomes `49973`.
    Stem,
    /// The parent directory, e.g. `1088/49973.sdf` becomes `1088` — the Kraken
    /// cache layout, where the directory is the ligand identifier.
    Parent,
    /// The path relative to the source root.
    Path,
}

#[derive(Debug, Subcommand)]
pub(crate) enum DbCommand {
    /// Featurize a directory of geometries into a reusable database.
    Build {
        /// Directory of ligand geometries to featurize (searched recursively).
        #[arg(long, value_name = "DIR")]
        source: PathBuf,
        /// Destination CSV; a `.manifest.json` sibling records provenance.
        #[arg(long, value_name = "CSV")]
        output: PathBuf,
        /// Treat each parent directory as one ligand and aggregate its
        /// conformers (`max_delta_qvbur_min` takes the minimum, per Kraken).
        #[arg(long)]
        group_by_parent: bool,
        /// Restrict to these geometry extensions (repeatable). Useful when a
        /// source tree mirrors the same conformers in more than one format.
        #[arg(long = "extension", value_name = "EXT")]
        extensions: Vec<String>,
        /// Which path component becomes the ligand label.
        #[arg(long, value_enum, default_value_t = DbLabel::Stem)]
        label_from: DbLabel,
        /// Donor element to locate (defaults to phosphorus).
        #[arg(long, default_value = "P")]
        donor_element: String,
        /// Sterimol axis recorded in the database.
        #[arg(long, value_enum, default_value_t = SterimolAxis::Bond)]
        sterimol_axis: SterimolAxis,
        /// Metal-centred integration sphere radius in ångströms.
        #[arg(long, default_value_t = 3.5)]
        sphere_radius: f32,
        /// Grid density in Å³ per point.
        #[arg(long, default_value_t = 0.01)]
        density: f32,
        /// Donor-to-virtual-metal distance in ångströms.
        #[arg(long, default_value_t = 2.28)]
        center_distance: f32,
        /// Bondi radius scale factor used by Morfeus.
        #[arg(long, default_value_t = 1.17)]
        radii_scale: f32,
    },
}

// Keep the largest argument groups in separate generated parsers. Putting all
// their flags directly in Command makes clap's debug-build stack frame too
// large for the Windows main thread, even before a command is dispatched.
#[derive(Debug, clap::Args)]
pub(crate) struct SearchArgs {
    /// Query ligand geometry (`.xyz`, `.sdf`, `.mol`). Omit it to run a
    /// pure constraint query, where the filters alone select the ligands.
    #[arg(long = "similar-to", visible_alias = "ligand", value_name = "FILE")]
    pub(crate) ligand: Option<PathBuf>,
    /// Database to search: a `stericx db build` table, a descriptors CSV, or
    /// a directory of geometries to featurize on the fly.
    #[arg(long = "database", visible_alias = "library", value_name = "DB|DIR")]
    pub(crate) library: PathBuf,
    /// Number of hits to report.
    #[arg(long, default_value_t = 10)]
    pub(crate) top: usize,
    /// Descriptor to order a constraint-only query by (default: the first
    /// constrained descriptor). Ignored when --similar-to is given.
    #[arg(long, value_name = "DESCRIPTOR")]
    pub(crate) sort_by: Option<String>,
    /// Sort a constraint-only query descending.
    #[arg(long)]
    pub(crate) descending: bool,
    /// Comma-separated descriptors defining similarity (default: shape
    /// envelope, %Vbur, quadrant asymmetry, and pyramidalization).
    #[arg(long)]
    pub(crate) features: Option<String>,
    /// Constraint such as `vbur=30..35`, `b5<7`, or `l>=8`. Repeatable.
    #[arg(long = "filter", value_name = "EXPR")]
    pub(crate) filters: Vec<String>,
    /// Keep ligands whose %Vbur falls in this range, e.g. `30:35`.
    #[arg(long, value_name = "LOW:HIGH")]
    pub(crate) vbur: Option<String>,
    /// Keep ligands whose Sterimol L falls in this range.
    #[arg(long, value_name = "LOW:HIGH")]
    pub(crate) l: Option<String>,
    /// Keep ligands whose Sterimol B1 falls in this range.
    #[arg(long, value_name = "LOW:HIGH")]
    pub(crate) b1: Option<String>,
    /// Keep ligands whose Sterimol B5 falls in this range.
    #[arg(long, value_name = "LOW:HIGH")]
    pub(crate) b5: Option<String>,
    /// Minimum %Vbur (inclusive).
    #[arg(long)]
    pub(crate) vbur_min: Option<f32>,
    /// Maximum %Vbur (inclusive).
    #[arg(long)]
    pub(crate) vbur_max: Option<f32>,
    /// Minimum Sterimol L (inclusive).
    #[arg(long)]
    pub(crate) l_min: Option<f32>,
    /// Maximum Sterimol L (inclusive).
    #[arg(long)]
    pub(crate) l_max: Option<f32>,
    /// Minimum Sterimol B1 (inclusive).
    #[arg(long)]
    pub(crate) b1_min: Option<f32>,
    /// Maximum Sterimol B1 (inclusive).
    #[arg(long)]
    pub(crate) b1_max: Option<f32>,
    /// Minimum Sterimol B5 (inclusive).
    #[arg(long)]
    pub(crate) b5_min: Option<f32>,
    /// Maximum Sterimol B5 (inclusive).
    #[arg(long)]
    pub(crate) b5_max: Option<f32>,
    /// Keep only candidates less buried than the query.
    #[arg(long)]
    pub(crate) less_bulky: bool,
    /// Keep only candidates more buried than the query.
    #[arg(long)]
    pub(crate) more_bulky: bool,
    /// Donor element to locate (defaults to phosphorus).
    #[arg(long, default_value = "P")]
    pub(crate) donor_element: String,
    /// Sterimol axis used for both query and library.
    #[arg(long, value_enum, default_value_t = SterimolAxis::Bond)]
    pub(crate) sterimol_axis: SterimolAxis,
    /// Output format.
    #[arg(long, value_enum, default_value_t = DescriptorFormat::Text)]
    pub(crate) format: DescriptorFormat,
    /// Metal-centred integration sphere radius in ångströms.
    #[arg(long, default_value_t = 3.5)]
    pub(crate) sphere_radius: f32,
    /// Grid density in Å³ per point.
    #[arg(long, default_value_t = 0.01)]
    pub(crate) density: f32,
    /// Donor-to-virtual-metal distance in ångströms.
    #[arg(long, default_value_t = 2.28)]
    pub(crate) center_distance: f32,
    /// Bondi radius scale factor used by Morfeus.
    #[arg(long, default_value_t = 1.17)]
    pub(crate) radii_scale: f32,
}

#[derive(Debug, clap::Args)]
#[cfg(feature = "research")]
pub(crate) struct FitArgs {
    /// Input `.sigpack` matrix.
    #[arg(long)]
    pub(crate) data: PathBuf,
    /// Row-aligned CSV containing Reaction_ID, Dataset_Split, and Ligand_Group.
    #[arg(long)]
    pub(crate) metadata: PathBuf,
    /// Destination model and scientific diagnostics JSON.
    #[arg(long)]
    pub(crate) output: PathBuf,
    /// Frozen predictions for every non-training row.
    #[arg(long)]
    pub(crate) predictions: PathBuf,
    /// Declared training descriptor method; sigpack does not infer populations.
    #[arg(long, default_value = "supplied_record_values", value_parser = ["supplied_record_values", "single_geometry", "supplied_weight_mean"])]
    pub(crate) descriptor_aggregation: String,
    /// Maximum number of non-intercept model terms.
    #[arg(long, default_value_t = 3)]
    pub(crate) max_terms: usize,
    /// Bootstrap coefficient-interval replicates.
    #[arg(long, default_value_t = 1_000)]
    pub(crate) bootstrap: usize,
    /// Response-permutation null replicates.
    #[arg(long, default_value_t = 500)]
    pub(crate) permutations: usize,
    /// Deterministic resampling seed.
    #[arg(long, default_value_t = 20_260_725)]
    pub(crate) seed: u64,
    /// Optional destination for a schema-3 portable model document.
    #[arg(long)]
    pub(crate) portable_model: Option<PathBuf>,
    /// Model identifier recorded in the portable document.
    #[arg(long)]
    pub(crate) model_id: Option<String>,
    /// Reaction family this model applies to, recorded verbatim.
    #[arg(long)]
    pub(crate) reaction_family: Option<String>,
    /// Catalyst metal this model applies to.
    #[arg(long)]
    pub(crate) catalyst_metal: Option<String>,
    /// Ligand class this model applies to.
    #[arg(long)]
    pub(crate) ligand_class: Option<String>,
    /// Provenance URL for the training data.
    #[arg(long)]
    pub(crate) source_url: Option<String>,
    /// Temperature the response refers to, in kelvin.
    #[arg(long)]
    pub(crate) response_temp_k: Option<f32>,
    /// Definition of the target's sign or magnitude, recorded in
    /// the portable model. No R/S assignment is inferred from numeric data.
    #[arg(long, requires = "portable_model")]
    pub(crate) response_sign_convention: Option<String>,
    /// Omit the bootstrap replicate ensemble from the portable model.
    ///
    /// The ensemble is what lets `screen` report an uncertainty interval
    /// without refitting, but it is the bulk of the document: one row per
    /// replicate per coefficient. Omit it when size matters more than
    /// self-sufficiency; screening then reports no bootstrap interval
    /// rather than inventing one.
    #[arg(long)]
    pub(crate) omit_bootstrap_ensemble: bool,
    /// Which direction of the response counts as better. Recorded in the
    /// portable model; screening refuses to rank without it.
    #[arg(long, value_enum, default_value_t = OptimizeDirection::Unspecified)]
    pub(crate) optimize: OptimizeDirection,
}

#[derive(Debug, clap::Args)]
#[cfg(feature = "research")]
pub(crate) struct ScreenArgs {
    /// Fitted model JSON produced by `stericx fit`.
    #[arg(value_name = "MODEL")]
    pub(crate) model: PathBuf,
    /// Library: a directory of geometries, a descriptors CSV, or a reaction
    /// CSV carrying `NBO_Charge` / `IR_Frequency`. May also be given as
    /// `--library`.
    #[arg(value_name = "LIBRARY")]
    pub(crate) library: Option<PathBuf>,
    /// The library, named explicitly. Equivalent to the positional form.
    #[arg(long = "library", value_name = "PATH", conflicts_with = "library")]
    pub(crate) library_flag: Option<PathBuf>,
    /// Report only the best N ligands (default: all).
    #[arg(long)]
    pub(crate) top: Option<usize>,
    /// Temperature used to convert predicted ΔΔG‡ into an ee.
    #[arg(long, default_value_t = 298.15)]
    pub(crate) temperature: f32,
    /// Keep only candidates the applicability domain calls `interpolation`.
    ///
    /// Off by default: an out-of-domain ligand is reported with its
    /// prediction and a warning, never silently dropped. When this is set
    /// the report states how many candidates were removed and why.
    #[arg(long, visible_alias = "inside-domain-only")]
    pub(crate) in_domain_only: bool,
    /// Rank ascending (smallest predicted value first), overriding the
    /// direction the model records.
    #[arg(long)]
    pub(crate) ascending: bool,
    /// Write a candidate deck for experimental review to this CSV path.
    ///
    /// A sidecar `<path>.meta.json` is written alongside it carrying the
    /// exact configuration and provenance needed to reproduce the deck.
    /// The deck never contains an experimental response: it is built from
    /// predictions and descriptors, so a blinded target cannot leak into it.
    #[arg(long, value_name = "CSV")]
    pub(crate) export_deck: Option<PathBuf>,
    /// Exclude ligands already tested experimentally, named in a CSV.
    ///
    /// Matched by stable identifier first, using the same column names the
    /// library accepts; a SMILES column is a secondary key applied only to
    /// entries no identifier resolved. Identifiers that match nothing are
    /// reported in full, never silently dropped.
    #[arg(long, value_name = "CSV")]
    pub(crate) exclude_tested: Option<PathBuf>,
    /// Select a diverse subset instead of the plain top of the ranking.
    ///
    /// Greedy maximal-marginal-relevance over the ranked pool, balancing
    /// predicted desirability against separation in the same standardized
    /// descriptor space the applicability domain uses. Off by default;
    /// ordinary ranking is untouched.
    #[arg(long)]
    pub(crate) diverse: bool,
    /// How strongly `--diverse` weights separation over desirability.
    ///
    /// 0 reproduces the ordinary ranking exactly, 1 ignores desirability
    /// after the first pick. Only meaningful with `--diverse`.
    #[arg(long, default_value_t = 0.5, value_name = "0..1")]
    pub(crate) diversity_weight: f64,
    /// Which statistic of the training set's nearest-neighbour spacing
    /// bounds the applicability domain. Every choice is derived from the
    /// training distribution recorded in the model; none is a free cutoff.
    #[arg(long, value_enum, default_value_t = DomainRuleArg::MaxNeighbor)]
    pub(crate) domain_rule: DomainRuleArg,
    /// Rank descending (largest predicted value first), overriding the
    /// direction the model records.
    #[arg(long, conflicts_with = "ascending")]
    pub(crate) descending: bool,
    /// Donor element to locate when featurizing a geometry library.
    #[arg(long, default_value = "P")]
    pub(crate) donor_element: String,
    /// Sterimol axis used when featurizing a geometry library.
    #[arg(long, value_enum, default_value_t = SterimolAxis::Bond)]
    pub(crate) sterimol_axis: SterimolAxis,
    /// Output format.
    #[arg(long, value_enum, default_value_t = DescriptorFormat::Text)]
    pub(crate) format: DescriptorFormat,
    /// Metal-centred integration sphere radius in ångströms.
    #[arg(long, default_value_t = 3.5)]
    pub(crate) sphere_radius: f32,
    /// Grid density in Å³ per point.
    #[arg(long, default_value_t = 0.01)]
    pub(crate) density: f32,
    /// Donor-to-virtual-metal distance in ångströms.
    #[arg(long, default_value_t = 2.28)]
    pub(crate) center_distance: f32,
    /// Bondi radius scale factor used by Morfeus.
    #[arg(long, default_value_t = 1.17)]
    pub(crate) radii_scale: f32,
}

#[derive(Debug, Subcommand)]
#[cfg(feature = "research")]
pub(crate) enum ModelCommand {
    /// Print a scientific summary of a saved model.
    Inspect {
        /// Model JSON written by `stericx fit`.
        #[arg(value_name = "MODEL")]
        model: PathBuf,
        /// Output format.
        #[arg(long, value_enum, default_value_t = ReportFormat::Text)]
        format: ReportFormat,
    },
    /// Check a saved model and report every problem found.
    Validate {
        /// Model JSON written by `stericx fit`.
        #[arg(value_name = "MODEL")]
        model: PathBuf,
        /// Output format.
        #[arg(long, value_enum, default_value_t = ReportFormat::Text)]
        format: ReportFormat,
        /// Treat warnings as failures.
        #[arg(long)]
        strict: bool,
    },
}

/// Which training-spacing statistic bounds the applicability domain.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
#[cfg(feature = "research")]
pub(crate) enum DomainRuleArg {
    /// Largest nearest-neighbour distance in the training set. Permissive:
    /// one isolated training point widens it for every candidate.
    MaxNeighbor,
    /// Mean + 1 standard deviation of the training nearest-neighbour distances.
    MeanPlusSd,
    /// Mean + 2 standard deviations of the training nearest-neighbour distances.
    #[value(name = "mean-plus-2sd")]
    MeanPlus2sd,
}

#[cfg(feature = "research")]
impl From<DomainRuleArg> for steric_x::model::DomainRule {
    fn from(value: DomainRuleArg) -> Self {
        match value {
            DomainRuleArg::MaxNeighbor => Self::MaxNeighbor,
            DomainRuleArg::MeanPlusSd => Self::MeanPlusSd,
            DomainRuleArg::MeanPlus2sd => Self::MeanPlusTwoSd,
        }
    }
}

/// Optimization direction recorded in a portable model.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
#[cfg(feature = "research")]
pub(crate) enum OptimizeDirection {
    /// Larger predictions are better.
    Maximize,
    /// Smaller predictions are better.
    Minimize,
    /// Larger absolute predictions are better, whatever the sign.
    MaximizeMagnitude,
    /// Do not record a direction.
    Unspecified,
}

#[cfg(feature = "research")]
impl From<OptimizeDirection> for steric_x::model::Optimization {
    fn from(value: OptimizeDirection) -> Self {
        match value {
            OptimizeDirection::Maximize => Self::Maximize,
            OptimizeDirection::Minimize => Self::Minimize,
            OptimizeDirection::MaximizeMagnitude => Self::MaximizeMagnitude,
            OptimizeDirection::Unspecified => Self::Unspecified,
        }
    }
}

/// Output format for the `model` subcommands.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
#[cfg(feature = "research")]
pub(crate) enum ReportFormat {
    /// Human-readable report.
    Text,
    /// One machine-readable JSON object.
    Json,
}

/// Output format for the `descriptors` subcommand.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
pub(crate) enum DescriptorFormat {
    /// Human-readable summary, one block per file.
    Text,
    /// One JSON array of per-file descriptor records.
    Json,
    /// Comma-separated table, one row per file (spreadsheet-ready).
    Csv,
}

/// Which axis defines the Sterimol frame.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
pub(crate) enum SterimolAxis {
    /// Donor → nearest bonded substituent (a P–C bond direction).
    Bond,
    /// Virtual metal → donor, along the lone pair. This is the convention
    /// Kraken and the ligand-descriptor literature use, and it applies the
    /// historical +0.40 Å Verloop correction to `L`.
    Coordination,
}

/// Historical Verloop/Morfeus correction added to the raw geometric Sterimol
/// `L` under the coordination-axis convention.
pub(crate) const STERIMOL_L_CORRECTION: f32 = 0.40;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn clap_parses_with_a_small_stack() {
        // Leave headroom below the Windows main thread's 1 MiB stack. The
        // generated parser previously overflowed before any command could run.
        std::thread::Builder::new()
            .stack_size(768 * 1024)
            .spawn(clap_accepts_all_command_contracts)
            .unwrap()
            .join()
            .unwrap();
    }

    #[test]
    fn clap_accepts_all_command_contracts() {
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "parse",
                "--csv",
                "reactions.csv",
                "--xyz-dir",
                "xyz",
                "--output",
                "data.sigpack",
            ])
            .is_ok()
        );
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "buried-volume",
                "--csv",
                "reactions.csv",
                "--xyz-dir",
                "xyz",
                "--output",
                "data_v2.sigpack",
                "--per-conformer-output",
                "conformers.csv",
            ])
            .is_ok()
        );
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "fit",
                "--data",
                "data.sigpack",
                "--metadata",
                "reactions.csv",
                "--output",
                "model.json",
                "--predictions",
                "frozen.csv",
            ])
            .is_ok()
        );
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "evaluate",
                "--data",
                "data.sigpack",
                "--metadata",
                "reactions.csv",
                "--model",
                "model.json",
                "--predictions",
                "frozen.csv",
                "--output",
                "evaluation.json",
            ])
            .is_ok()
        );
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "predict",
                "--data",
                "data.sigpack",
                "--weights",
                "weights.json",
            ])
            .is_ok()
        );
        assert!(
            Cli::try_parse_from(["stericx", "simulate", "--ddg", "1.82", "--temp", "298.15",])
                .is_ok()
        );
        assert!(
            Cli::try_parse_from([
                "stericx",
                "descriptors",
                "ligand_a.xyz",
                "ligand_b.sdf",
                "--sterimol-axis",
                "coordination",
                "--format",
                "csv",
            ])
            .is_ok()
        );
        #[cfg(feature = "research")]
        assert!(Cli::try_parse_from(["stericx", "model", "inspect", "model.json"]).is_ok());
        #[cfg(feature = "research")]
        assert!(
            Cli::try_parse_from([
                "stericx",
                "model",
                "validate",
                "model.json",
                "--format",
                "json",
                "--strict",
            ])
            .is_ok()
        );
        // Both `model` subcommands require exactly one model path.
        assert!(Cli::try_parse_from(["stericx", "model", "inspect"]).is_err());
        assert!(Cli::try_parse_from(["stericx", "model"]).is_err());
        #[cfg(not(feature = "research"))]
        for command in [
            "parse",
            "buried-volume",
            "fit",
            "evaluate",
            "predict",
            "model",
            "screen",
        ] {
            assert!(
                Cli::try_parse_from(["stericx", command, "--help"])
                    .is_err_and(|e| e.kind() == clap::error::ErrorKind::InvalidSubcommand)
            );
        }
        // `descriptors` requires at least one input file.
        assert!(Cli::try_parse_from(["stericx", "descriptors"]).is_err());
    }
}

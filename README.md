# Sibling Disease Correlation Analysis

Statistical analysis and visualization of sibling disease correlations using health records data, examining the effects of various confounders including parental age, parental psychiatric history, geographic location, and sibling age gaps.

## Overview

This project investigates how multiple factors influence disease risk in siblings through comprehensive statistical modeling and geographic visualization. The analysis includes:

- **State and county-level spatial effects** on disease risk
- **Parental age effects** (>36 years) on child disease outcomes
- **Parental psychiatric history** impact on child health
- **Sibling age gap** influences on disease correlation
- **Geographic visualization** of disease-specific state effects

## Key Features

- **Log-scale visualizations** with detailed grids for precise OR reading
- **Publication-ready plots** with professional styling
- **Statistical rigor**: Mixed-effects models (GLMER) with state/county random effects
- **Significant effects only**: Displays only results where CI doesn't cross 1
- **Comprehensive geographic analysis**: 89 diseases × 50 states
- **Multiple visualization types**: Scatter plots, bar charts, geographic heat maps

## Requirements

### R Dependencies
```r
install.packages("lme4")
```

### Python Dependencies
```bash
pip install pandas numpy matplotlib scipy plotly kaleido
```

## Repository Structure

### Analysis Scripts

**Statistical Modeling:**
- `run_confounders_plus.r` - Main R script for GLMER/GLM regression analysis

**Visualization Scripts:**
- `plot_gap_odds_ratios.py` - Sibling age gap effects (3 gap categories + comparison)
- `plot_parental_psychiatric.py` - Parental psychiatric condition effects (father/mother/both + scatter)
- `plot_parental_age_comparison.py` - Parental age >36 effects by disease system
- `plot_state_maps_plotly.py` - Geographic state maps with log-scale colorbars
- `plot_state_specific_ORs.py` - State-specific OR plots (horizontal layout)
- `plot_states.py` - State-level disease risk visualization
- `plot_sysytem_effects.py` - Disease system comparison plots
- `compare_results_c_s.py` - State vs county cluster correlation analysis

### Reference Data
- `dis2name.py` - Disease code to human-readable name mapping
- `dis2system.csv` - Disease to physiological system classification
- `state_fips_to_name.csv` - FIPS codes to state names/abbreviations
- `county_fips_list.csv` - County FIPS code reference

### Documentation
- `CLAUDE.md` - Detailed guide for Claude Code development workflow
- `README.md` - This file

## Usage

### 1. Statistical Analysis (R)

```bash
Rscript run_confounders_plus.r
```

**Input**: CSV files matching `*_sibv7_freq_discrete.csv` in `~/Desktop/confounders/`

**Output**: `Balanced_sibs.csv` with coefficients, odds ratios, and confidence intervals

**Configuration** (edit script):
- `USE_MIXED_FIRST` - Use GLMER vs GLM
- `INCLUDE_AGE` - Include age as confounder
- `USE_SIB_GAP` - Binary vs categorical gap coding
- `TIME_LIMIT_SECS` - Maximum fit time (default 180s)

### 2. Generate Visualizations (Python)

**Sibling age gap effects:**
```bash
python plot_gap_odds_ratios.py
```
Outputs: 3 individual gap plots + 1 comparison plot

**Parental psychiatric effects:**
```bash
python plot_parental_psychiatric.py
```
Outputs: 3 individual effects + 1 comparison + 1 scatter plot

**Parental age comparison:**
```bash
python plot_parental_age_comparison.py
```
Outputs: 1 overall + 4 disease system-specific plots

**State-specific geographic maps:**
```bash
python plot_state_maps_plotly.py
```
Outputs: 89 individual state maps (one per disease with significant effects)

**State-specific OR analysis:**
```bash
python plot_state_specific_ORs.py
```
Outputs: 89 horizontal OR plots + summary heatmap + CSV summaries

## Key Findings

### Geographic Variation
- **89 diseases** show significant state-specific effects
- **50 states** have significant effects on at least one disease
- **Top affected states**: New York (88 diseases), Oklahoma (87), California (86)

### Diseases with Most Geographic Variation
1. Celiac Disease - 48 states
2. Developmental Disorder - 48 states
3. Learning Disability - 48 states
4. Streptococcal Infection - 48 states
5. Psoriasis - 47 states

### Parental Effects
- **Parental psychiatric correlation**: r = 0.940 (father vs mother effects highly correlated)
- **Parental age correlation**: r = 0.948 (paternal vs maternal age >36 effects)
- Strong evidence for shared genetic/environmental mechanisms

## Visualization Features

All plots include:
- ✅ Log scale for odds ratios
- ✅ Detailed grid lines (major and minor)
- ✅ Tight axis limits based on actual CI ranges
- ✅ Vertical colorbars with balanced proportions
- ✅ High-resolution PDF output (publication-ready)
- ✅ Only statistically significant effects (CI ≠ 1)

## Model Specifications

### Fixed Effects
- Sex, sibling birth order, sibling age gap
- Paternal age (≤25, 26-36, >36)
- Maternal age (≤25, 26-36, >36)
- Urbanization (rural, suburban, urban)
- Geographic direction (N, S, E, W)
- Parental psychiatric history (none, father, mother, both)
- Disease frequency band (low, medium, high)
- Years visible (centered)

### Random Effects
- State-level: `(1|state)`
- County cluster-level: `(1|county_cluster)`

### Statistical Method
- **Primary**: GLMER with logit link (Laplace approximation)
- **Fallback**: GLM with logit link (if GLMER fails to converge)
- **Optimizer**: BOBYQA with increased maxfun (100,000)
- **Weights**: Aggregated counts

## Output Structure

### Generated Files
- **Individual plots**: Separate PDFs for each analysis dimension
- **Comparison plots**: Side-by-side multi-category comparisons
- **Summary CSVs**: Statistical summaries and metadata
- **Geographic maps**: State choropleth maps with log-scale coloring

### Typical Output Sizes
- Individual plots: ~35-80K per PDF
- State maps: ~78K per PDF
- Total visualization output: ~30-40MB for complete analysis

## Contributing

This repository contains analysis code for academic research. For questions or collaboration inquiries, please open an issue.

## Citation

If you use this code or analysis approach in your research, please cite appropriately.

## License

[Specify your license here]

---

**Generated with assistance from Claude Code**

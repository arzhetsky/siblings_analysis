# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a biomedical research project analyzing sibling disease correlations using health records data. The project investigates how various confounders (parental age, sex, birth gap, geographic location, parental psychiatric history, etc.) affect disease risk in siblings across different disease systems.

The analysis involves:
- Mixed-effects regression modeling (GLMER) with state/county-level random effects
- Geographic visualization of disease odds ratios across US states and counties
- Cross-disease comparisons by disease system (Psychiatric, Neurodevelopmental, Infectious, Cancer, Immune, etc.)
- Parental health history effects (particularly psychiatric conditions)

## Key Architecture

### Analysis Pipeline
1. **R Statistical Modeling** (`run_confounders_plus.r`): Core regression analysis
   - Reads CSV files matching pattern `*_sibv7_freq_discrete.csv` from `~/Desktop/confounders/`
   - Fits GLMER (generalized linear mixed-effects models) or falls back to GLM
   - Outputs: `Balanced_sibs.csv` with coefficients, odds ratios, confidence intervals, p-values

2. **Python Visualization Scripts**: Generate publication-quality plots from regression results
   - `plot_states.py`: Geographic choropleth maps of state-level odds ratios
   - `compare_results_c_s.py`: Correlation plots between state and county-cluster results
   - `plot_sysytem_effects.py`: Disease system comparisons (father vs mother effects)
   - `plot_sibs_new.py`: Forest plots of confounder effects per disease

### Data Flow
```
CSV input files (*_sibv7_freq_discrete.csv)
  ↓
R modeling (run_confounders_plus.r)
  ↓
Results CSV (confounders_state_fixed_effects_results.csv, confounders_county_cluster_results.csv)
  ↓
Python visualization scripts
  ↓
PDF output files
```

### Data Files
- **Input CSVs**: Disease-specific files with columns for sex, sib_number, gap, age, parental_age, urbanization, direction, parental psychiatric history, frequency bands, years_visible, group (state/county), count
- **Results CSVs**: Columns include disease, term (coefficient name), estimate, std_error, z_value, p_value, odds_ratio, or_lower_95, or_upper_95
- **Geographic shapefiles**: US Census boundary files (cb_2018_us_state_500k.*, cb_2018_us_county_500k.*)
- **Mapping files**:
  - `dis2name.py`: Disease code → human-readable name
  - `dis2system.csv`: Disease → physiological system classification
  - `state_fips_to_name.csv`: FIPS codes → state names
  - `county_fips_list.csv`: County FIPS codes

## Development Commands

### Running Statistical Analysis
```bash
# Main regression analysis
Rscript run_confounders_plus.r

# Note: Script expects data in ~/Desktop/confounders/ directory
# Outputs to ~/Desktop/confounders/Balanced_sibs.csv
```

### Generating Visualizations
```bash
# Generate state-level disease maps (requires geopandas)
python plot_states.py

# Compare state vs county results
python compare_results_c_s.py

# Plot disease system effects
python plot_sysytem_effects.py

# Plot per-disease confounder effects
python plot_sibs_new.py
```

### Python Dependencies
- pandas, matplotlib, numpy, seaborn
- geopandas (for geographic visualizations)
- plotly (optional, for interactive maps in claude_tst.py)

### R Dependencies
- lme4 (for GLMER modeling)

## R Modeling Configuration

The `run_confounders_plus.r` script has modeling toggles at the top:
- `USE_MIXED_FIRST`: TRUE to use GLMER with random effects, FALSE for fixed-effects GLM only
- `INCLUDE_AGE`: Include age as a confounder
- `USE_SIB_GAP`: Collapse gap categories to binary (1-10 years vs >10 years)
- `RELEVEL_SIB_GAP`: Change reference level for sib_gap
- `TIME_LIMIT_SECS`: Maximum time per model fit (default 180s)
- `MAXFUN_BOBYQA`: Maximum function evaluations for optimizer

### Model Structure
The R script builds hierarchical models with:
- **Fixed effects**: sex, sib_number, gap/sib_gap, age (optional), paternal_age, maternal_age, urbanization_group, direction, parental_psych (4-level factor), frequency_band, years_visible
- **Random effects**: `(1|group)` where group is state or county cluster
- **Interaction**: `sib_gap:sib_number` or `gap:sib_number`
- **Link function**: logit (for binary outcomes)
- **Weights**: by count (aggregated data)

## Visualization Patterns

### Geographic Maps
- Use geopandas for state/county boundary plotting
- Log-normalized color scales for odds ratios
- Viridis or custom colormaps
- Output to PDF for publication

### Forest Plots
- Error bars show 95% CI
- Horizontal line at OR=1 (null effect)
- LaTeX rendering for axis labels when available

### System Comparisons
- Filter by disease system (to_plot list)
- Color-code by system using colormap
- Plot father vs mother effects with error bars
- Alpha transparency based on CI significance

## Important Context

### Disease Systems
The project groups diseases into physiological systems: Psychiatric, Neurodevelopmental, Musculoskeletal, Dermatologic, Hematologic, Endocrine, Ophthalmic, Congenital, Infectious, Immune, Neurologic, Cardiovascular, Digestive, Respiratory, Obstetrics, Hepatic, Metabolic, Genitourinary, Ear, Renal, Neoplasm, Cancer, Other.

### Key Variables
- **sib_number**: Older (1) vs Younger (2) sibling
- **gap**: Age gap between siblings (<4, 1-3, 4-6, 7-10, >10 years)
- **urbanization_group**: 1=Rural (baseline), 2=Suburban, 3=Urban
- **direction**: Geographic region (N, S, E, W)
- **parental_psych**: 4-level factor (none, father, mother, both)
- **frequency_band**: Disease frequency (low, medium, high)

### Geographic Variables
- State-level: Fixed effects via dummy variables (state1, state2, etc.)
- County-level: Random effects via clustering
- FIPS codes used for geographic identification

## File Organization
- Main analysis scripts in root directory
- Old/archived versions in `old/` subdirectory
- PDF outputs for figures
- CSV outputs for results tables

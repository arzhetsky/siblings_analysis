import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name
from matplotlib.ticker import LogLocator
import os

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Read state mapping
state_map = pd.read_csv("state_fips_to_name.csv")
fips_to_name = {}
fips_to_abbr = {}
for _, row in state_map.iterrows():
    fips_code = str(row["state_fips"]).zfill(2)
    fips_to_name[fips_code] = row["state_name"]
    fips_to_abbr[fips_code] = row["state_abbr"]

print("Finding diseases with significant state-specific effects...")

# Get all diseases
diseases = sorted(df["disease"].unique())

# Create output directory for individual disease plots
os.makedirs("state_specific_plots", exist_ok=True)

# Track summary statistics
summary_data = []
diseases_with_sig_states = []

for disease in diseases:
    # Get all state terms for this disease
    disease_data = df[df["disease"] == disease]
    state_data = disease_data[disease_data["term"].str.startswith("state")].copy()

    if len(state_data) == 0:
        continue

    # Filter for significant effects only (CI doesn't cross 1)
    sig_state_data = state_data[
        (state_data["or_lower_95"] > 1) | (state_data["or_upper_95"] < 1)
    ].copy()

    if len(sig_state_data) == 0:
        continue

    diseases_with_sig_states.append(disease)

    # Extract state codes and map to names
    sig_state_data["state_code"] = sig_state_data["term"].str.replace("state", "")
    sig_state_data["state_name"] = sig_state_data["state_code"].map(fips_to_name)
    sig_state_data["state_abbr"] = sig_state_data["state_code"].map(fips_to_abbr)

    # Sort by odds ratio
    sig_state_data = sig_state_data.sort_values("odds_ratio", ascending=True)

    # Count significant states
    n_sig_states = len(sig_state_data)
    n_increased = len(sig_state_data[sig_state_data["or_lower_95"] > 1])
    n_decreased = len(sig_state_data[sig_state_data["or_upper_95"] < 1])

    summary_data.append({
        "disease": disease,
        "n_sig_states": n_sig_states,
        "n_increased": n_increased,
        "n_decreased": n_decreased
    })

    # Create plot for this disease
    fig, ax = plt.subplots(figsize=(14, max(8, n_sig_states * 0.3)))

    states = sig_state_data["state_abbr"].values
    odds_ratios = sig_state_data["odds_ratio"].values
    or_lower = sig_state_data["or_lower_95"].values
    or_upper = sig_state_data["or_upper_95"].values

    # Calculate error bars
    yerr_lower = odds_ratios - or_lower
    yerr_upper = or_upper - odds_ratios

    # Y positions
    y_pos = np.arange(len(states))

    # Color by direction
    colors = ['red' if ol > 1 else 'blue' for ol in or_lower]

    # Plot horizontal lines and error bars
    for i, (state, or_val, or_l, or_u, color) in enumerate(zip(states, odds_ratios, or_lower, or_upper, colors)):
        # Error bars
        ax.errorbar(or_val, y_pos[i],
                   xerr=[[yerr_lower[i]], [yerr_upper[i]]],
                   fmt='none', ecolor=color, capsize=4, capthick=1.5,
                   linewidth=1.5, alpha=0.6)

        # Horizontal line at OR value
        ax.hlines(y_pos[i], or_val * 0.98, or_val * 1.02,
                 colors=color, linewidth=4, alpha=0.9)

        # Point at OR value
        ax.scatter(or_val, y_pos[i], c=color, s=100, alpha=0.8,
                  edgecolors='black', linewidth=1, zorder=3)

    # Add vertical line at OR=1
    ax.axvline(x=1, color='black', linestyle='--', linewidth=2, alpha=0.5)

    # Format y-axis with state names
    ax.set_yticks(y_pos)
    ax.set_yticklabels(states, fontsize=10)

    # Labels and title
    disease_label = dis2name.get(disease, disease.replace('_', ' '))
    ax.set_ylabel('State', fontsize=14, fontweight='bold')
    ax.set_xlabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
    ax.set_title(f'{disease_label}\nState-Specific Effects (Significant Only)\n' +
                 f'{n_increased} increased risk, {n_decreased} decreased risk',
                 fontsize=16, fontweight='bold')
    ax.set_xscale('log')

    # Calculate tight x-axis limits
    x_min = np.min(or_lower) * 0.9
    x_max = np.max(or_upper) * 1.1

    # Add detailed grid
    ax.grid(True, which='major', axis='x', linestyle='-', alpha=0.4, linewidth=0.8)
    ax.grid(True, which='minor', axis='x', linestyle=':', alpha=0.2, linewidth=0.5)
    ax.grid(True, which='major', axis='y', linestyle='-', alpha=0.2, linewidth=0.5)

    # Set x-axis limits and ticks
    ax.set_xlim([x_min, x_max])

    ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
    ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='red', alpha=0.8, label='Increased risk (OR > 1)'),
        Patch(facecolor='blue', alpha=0.8, label='Decreased risk (OR < 1)')
    ]
    ax.legend(handles=legend_elements, loc='best', fontsize=11)

    plt.tight_layout()
    filename = f"state_specific_plots/{disease}_state_effects.pdf"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Saved: {filename} ({n_sig_states} states)")
    plt.close()

# Create summary DataFrame
summary_df = pd.DataFrame(summary_data)
summary_df = summary_df.sort_values("n_sig_states", ascending=False)

print(f"\nTotal diseases with significant state effects: {len(diseases_with_sig_states)}")
print(f"\nTop 10 diseases by number of significant states:")
print(summary_df.head(10).to_string(index=False))

# Save summary
summary_df.to_csv("state_specific_effects_summary.csv", index=False)
print("\nSaved: state_specific_effects_summary.csv")


# === Create summary heatmap showing which diseases have state effects ===
print("\nGenerating summary heatmap...")

# Get top diseases with most state effects
top_diseases = summary_df.head(20)["disease"].values

# Create matrix for heatmap
all_states = sorted(set([code for code in fips_to_abbr.keys()]))
matrix_data = []
disease_labels = []

for disease in top_diseases:
    disease_data = df[df["disease"] == disease]
    state_data = disease_data[disease_data["term"].str.startswith("state")].copy()

    row = []
    for state_code in all_states:
        state_term = f"state{state_code}"
        state_row = state_data[state_data["term"] == state_term]

        if len(state_row) > 0:
            or_val = state_row.iloc[0]["odds_ratio"]
            or_lower = state_row.iloc[0]["or_lower_95"]
            or_upper = state_row.iloc[0]["or_upper_95"]

            # Only show if significant
            if or_lower > 1 or or_upper < 1:
                row.append(or_val)
            else:
                row.append(np.nan)
        else:
            row.append(np.nan)

    matrix_data.append(row)
    disease_labels.append(dis2name.get(disease, disease.replace('_', ' ')))

matrix = np.array(matrix_data)

# Create heatmap
fig, ax = plt.subplots(figsize=(20, 12))

# Use custom colormap centered at 1
from matplotlib.colors import LogNorm, TwoSlopeNorm
vmin = np.nanmin(matrix)
vmax = np.nanmax(matrix)

# Plot heatmap
im = ax.imshow(matrix, aspect='auto', cmap='RdBu_r',
              norm=TwoSlopeNorm(vmin=vmin, vcenter=1.0, vmax=vmax),
              interpolation='nearest')

# Set ticks
state_labels = [fips_to_abbr[code] for code in all_states]
ax.set_xticks(np.arange(len(state_labels)))
ax.set_yticks(np.arange(len(disease_labels)))
ax.set_xticklabels(state_labels, rotation=90, fontsize=9)
ax.set_yticklabels(disease_labels, fontsize=10)

# Labels and title
ax.set_xlabel('State', fontsize=14, fontweight='bold')
ax.set_ylabel('Disease', fontsize=14, fontweight='bold')
ax.set_title('State-Specific Disease Risk (Significant Effects Only)\nTop 20 Diseases by Number of States with Significant Effects',
             fontsize=16, fontweight='bold')

# Add colorbar
cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Odds Ratio', fontsize=12, fontweight='bold')

# Add grid
ax.set_xticks(np.arange(len(state_labels)) - 0.5, minor=True)
ax.set_yticks(np.arange(len(disease_labels)) - 0.5, minor=True)
ax.grid(which='minor', color='gray', linestyle='-', linewidth=0.5, alpha=0.3)

plt.tight_layout()
plt.savefig("state_specific_effects_heatmap.pdf", dpi=300, bbox_inches='tight')
print("Saved: state_specific_effects_heatmap.pdf")
plt.close()


# === Create state-level summary showing which states have most effects ===
print("\nGenerating state-level summary...")

state_summary = []

for state_code in all_states:
    state_term = f"state{state_code}"
    state_effects = df[df["term"] == state_term].copy()

    # Filter for significant
    sig_effects = state_effects[
        (state_effects["or_lower_95"] > 1) | (state_effects["or_upper_95"] < 1)
    ]

    if len(sig_effects) > 0:
        n_increased = len(sig_effects[sig_effects["or_lower_95"] > 1])
        n_decreased = len(sig_effects[sig_effects["or_upper_95"] < 1])

        state_summary.append({
            "state": fips_to_abbr.get(state_code, state_code),
            "state_name": fips_to_name.get(state_code, "Unknown"),
            "n_sig_diseases": len(sig_effects),
            "n_increased": n_increased,
            "n_decreased": n_decreased
        })

state_summary_df = pd.DataFrame(state_summary)
state_summary_df = state_summary_df.sort_values("n_sig_diseases", ascending=False)

print(f"\nStates with significant effects on disease risk:")
print(state_summary_df.to_string(index=False))

state_summary_df.to_csv("state_level_effects_summary.csv", index=False)
print("\nSaved: state_level_effects_summary.csv")

print(f"\n{'='*80}")
print(f"Summary:")
print(f"  - {len(diseases_with_sig_states)} diseases have significant state-specific effects")
print(f"  - {len(state_summary_df)} states have significant effects on at least one disease")
print(f"  - Individual disease plots saved to: state_specific_plots/")
print(f"{'='*80}")

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Gap terms to plot
gap_terms = ["gap4-6", "gap7-10", "gap>10"]
gap_labels = ["4-6 years", "7-10 years", ">10 years"]

# Get unique diseases
diseases = sorted(df["disease"].unique())

# Create separate file for each gap category
for idx, (gap_term, gap_label) in enumerate(zip(gap_terms, gap_labels)):
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))

    # Filter data for this gap term
    gap_data = df[df["term"] == gap_term].copy()

    # Merge with disease list to get all diseases
    gap_data = gap_data.set_index("disease")

    # Sort by odds ratio
    gap_data = gap_data.sort_values("odds_ratio", ascending=True)

    diseases_in_plot = gap_data.index.tolist()
    odds_ratios = gap_data["odds_ratio"].values
    or_lower = gap_data["or_lower_95"].values
    or_upper = gap_data["or_upper_95"].values

    # Calculate error bars
    yerr_lower = odds_ratios - or_lower
    yerr_upper = or_upper - odds_ratios

    # X positions
    x_pos = np.arange(len(diseases_in_plot))

    # Plot
    ax.errorbar(x_pos, odds_ratios,
                yerr=[yerr_lower, yerr_upper],
                fmt='o', markersize=5, capsize=3, capthick=1,
                color='steelblue', ecolor='lightblue', alpha=0.8)

    # Add horizontal line at OR=1
    ax.axhline(y=1, color='red', linestyle='--', linewidth=1.5, alpha=0.7)

    # Format x-axis with disease names
    disease_labels = [dis2name.get(dis, dis.replace('_', ' ')) for dis in diseases_in_plot]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(disease_labels, rotation=45, ha='right', fontsize=8)

    # Labels and title
    ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
    ax.set_ylabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
    ax.set_title(f'Sibling Age Gap: {gap_label}', fontsize=16, fontweight='bold')
    ax.set_yscale('log')

    # Calculate tight y-axis limits based on CI
    y_min = np.min(or_lower) * 0.9
    y_max = np.max(or_upper) * 1.1

    # Add detailed grid
    ax.grid(True, which='major', axis='y', linestyle='-', alpha=0.4, linewidth=0.8)
    ax.grid(True, which='minor', axis='y', linestyle=':', alpha=0.2, linewidth=0.5)
    ax.grid(True, which='major', axis='x', linestyle='-', alpha=0.2, linewidth=0.5)

    # Set y-axis limits and ticks
    ax.set_ylim([y_min, y_max])

    # Add explicit OR value ticks for easier reading
    from matplotlib.ticker import LogLocator, FuncFormatter
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
    ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

    plt.tight_layout()

    # Create filename from gap term
    filename = f"sibling_age_gap_{gap_term.replace('>', 'gt').replace('-', '_')}.pdf"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Saved: {filename}")
    plt.close()


# Alternative version: Single plot with all gap terms side-by-side for selected diseases
print("\nGenerating comparison plot for selected diseases...")

# Select diseases with significant effects
selected_diseases = []
for disease in diseases:
    disease_data = df[(df["disease"] == disease) & (df["term"].isin(gap_terms))]
    # Include if any gap term has significant effect (CI doesn't cross 1)
    for _, row in disease_data.iterrows():
        if row["or_upper_95"] < 1 or row["or_lower_95"] > 1:
            selected_diseases.append(disease)
            break

selected_diseases = sorted(set(selected_diseases))[:30]  # Limit to 30 diseases for readability

fig, ax = plt.subplots(figsize=(16, 10))

# Width of bars
bar_width = 0.25
x_pos = np.arange(len(selected_diseases))

colors = ['#1f77b4', '#ff7f0e', '#2ca02c']

# Collect all data first to determine y-axis limits
all_or_lower = []
all_or_upper = []

for idx, (gap_term, gap_label) in enumerate(zip(gap_terms, gap_labels)):
    odds_ratios = []
    or_lower = []
    or_upper = []

    for disease in selected_diseases:
        disease_data = df[(df["disease"] == disease) & (df["term"] == gap_term)]
        if len(disease_data) > 0:
            odds_ratios.append(disease_data.iloc[0]["odds_ratio"])
            or_lower.append(disease_data.iloc[0]["or_lower_95"])
            or_upper.append(disease_data.iloc[0]["or_upper_95"])
        else:
            odds_ratios.append(np.nan)
            or_lower.append(np.nan)
            or_upper.append(np.nan)

    odds_ratios = np.array(odds_ratios)
    or_lower = np.array(or_lower)
    or_upper = np.array(or_upper)

    # Store for y-axis limit calculation
    all_or_lower.extend(or_lower[~np.isnan(or_lower)])
    all_or_upper.extend(or_upper[~np.isnan(or_upper)])

    # Calculate error bars
    yerr_lower = odds_ratios - or_lower
    yerr_upper = or_upper - odds_ratios

    # Plot horizontal lines at OR values with error bars
    positions = x_pos + idx * bar_width

    # Plot error bars
    ax.errorbar(positions, odds_ratios,
                yerr=[yerr_lower, yerr_upper],
                fmt='none', ecolor=colors[idx], capsize=4, capthick=1.5,
                linewidth=1.5, alpha=0.8, zorder=3)

    # Plot horizontal lines at OR values
    for i, pos in enumerate(positions):
        if not np.isnan(odds_ratios[i]):
            ax.hlines(odds_ratios[i], pos - bar_width/2, pos + bar_width/2,
                     colors=colors[idx], linewidth=3, alpha=0.9,
                     label=gap_label if i == 0 else '', zorder=4)

# Add alternating background colors for each disease (before other elements)
# Need to set y-limits first to get proper background spans
y_min_temp = np.min(all_or_lower) * 0.9
y_max_temp = np.max(all_or_upper) * 1.1

for i in range(len(selected_diseases)):
    if i % 2 == 0:  # Even indices get light grey background
        center = i + bar_width
        ax.axvspan(center - 0.5, center + 0.5, facecolor='lightgrey', alpha=0.2, zorder=0)

# Add horizontal line at OR=1
ax.axhline(y=1, color='red', linestyle='--', linewidth=2, alpha=0.7, label='No effect (OR=1)', zorder=1)

# Format x-axis
disease_labels = [dis2name.get(dis, dis.replace('_', ' ')) for dis in selected_diseases]
ax.set_xticks(x_pos + bar_width)
ax.set_xticklabels(disease_labels, rotation=45, ha='right', fontsize=9)

# Labels and formatting
ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
ax.set_ylabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
ax.set_title('Sibling Age Gap Effects on Disease Risk\n(Significant Effects Only)',
             fontsize=16, fontweight='bold')
ax.set_yscale('log')

# Calculate tight y-axis limits
y_min = np.min(all_or_lower) * 0.9
y_max = np.max(all_or_upper) * 1.1

# Add detailed grid (on top of backgrounds but behind data)
ax.grid(True, which='major', axis='y', linestyle='-', alpha=0.4, linewidth=0.8, zorder=2)
ax.grid(True, which='minor', axis='y', linestyle=':', alpha=0.2, linewidth=0.5, zorder=2)
ax.grid(True, which='major', axis='x', linestyle='-', alpha=0.2, linewidth=0.5, zorder=2)

# Set y-axis limits and ticks
ax.set_ylim([y_min, y_max])

# Add explicit OR value ticks for easier reading
from matplotlib.ticker import LogLocator
ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

ax.legend(loc='upper left', fontsize=11)

plt.tight_layout()
plt.savefig("sibling_age_gap_comparison_selected.pdf", dpi=300, bbox_inches='tight')
print("Saved: sibling_age_gap_comparison_selected.pdf")
plt.close()

print(f"\nProcessed {len(selected_diseases)} diseases with significant age gap effects")

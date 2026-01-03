import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Sibling number terms to plot
sib_terms = ["sib_numberYounger", "sib_numberYounger:gap4-6",
             "sib_numberYounger:gap7-10", "sib_numberYounger:gap>10"]
sib_labels = ["Younger sibling (main)", "Younger × gap 4-6 yrs",
              "Younger × gap 7-10 yrs", "Younger × gap >10 yrs"]

# Get unique diseases
diseases = sorted(df["disease"].unique())

print(f"Total diseases: {len(diseases)}")

# Filter to diseases with sibling number data
diseases_with_sib = []
for disease in diseases:
    disease_data = df[(df["disease"] == disease) & (df["term"].isin(sib_terms))]
    if len(disease_data) > 0:
        diseases_with_sib.append(disease)

print(f"Diseases with sibling number data: {len(diseases_with_sib)}")

# === PLOT 1: Create separate file for each sibling number term ===
for idx, (sib_term, sib_label) in enumerate(zip(sib_terms, sib_labels)):
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))

    # Filter data for this term
    sib_data = df[df["term"] == sib_term].copy()
    sib_data = sib_data.set_index("disease")

    # Sort by odds ratio (descending to show highest risk first)
    sib_data = sib_data.sort_values("odds_ratio", ascending=False)

    diseases_in_plot = sib_data.index.tolist()
    odds_ratios = sib_data["odds_ratio"].values
    or_lower = sib_data["or_lower_95"].values
    or_upper = sib_data["or_upper_95"].values
    p_values = sib_data["p_value"].values

    # Calculate error bars
    yerr_lower = odds_ratios - or_lower
    yerr_upper = or_upper - odds_ratios

    # X positions
    x_pos = np.arange(len(diseases_in_plot))

    # Color by significance and direction
    colors = []
    for or_val, or_l, or_u, p in zip(odds_ratios, or_lower, or_upper, p_values):
        if or_u < 1 and p < 0.05:  # Protective, significant
            colors.append('green')
        elif or_l > 1 and p < 0.05:  # Risk, significant
            colors.append('red')
        else:  # Not significant
            colors.append('gray')

    # Plot
    ax.scatter(x_pos, odds_ratios, c=colors, s=50, alpha=0.7, zorder=3)
    ax.errorbar(x_pos, odds_ratios,
                yerr=[yerr_lower, yerr_upper],
                fmt='none', ecolor='lightgray', capsize=2, capthick=1,
                alpha=0.6, zorder=2)

    # Add horizontal line at OR=1
    ax.axhline(y=1, color='black', linestyle='--', linewidth=1.5, alpha=0.5)

    # Format x-axis with disease names
    disease_labels = [dis2name.get(dis, dis.replace('_', ' ')) for dis in diseases_in_plot]
    ax.set_xticks(x_pos)
    ax.set_xticklabels(disease_labels, rotation=45, ha='right', fontsize=8)

    # Labels and title
    ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
    ax.set_ylabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
    ax.set_title(sib_label, fontsize=16, fontweight='bold')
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
    from matplotlib.ticker import LogLocator
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
    ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

    plt.tight_layout()

    # Create filename from term
    filename = f"sib_number_{sib_term.replace(':', '_').replace('>', 'gt').replace('-', '_')}.pdf"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Saved: {filename}")
    plt.close()


# === PLOT 2: Grouped comparison for selected diseases ===
print("\nGenerating comparison plot for selected diseases...")

# Select diseases with significant sibling number effects
selected_diseases = []
for disease in diseases_with_sib:
    disease_data = df[(df["disease"] == disease) & (df["term"].isin(sib_terms))]
    # Include if any term has significant effect
    for _, row in disease_data.iterrows():
        if row["p_value"] < 0.05 and (row["or_upper_95"] < 1 or row["or_lower_95"] > 1):
            selected_diseases.append(disease)
            break

selected_diseases = sorted(set(selected_diseases))[:40]  # Limit to 40 diseases

fig, ax = plt.subplots(figsize=(18, 10))

# Width of bars
bar_width = 0.20
x_pos = np.arange(len(selected_diseases))

colors = ['#3498db', '#e74c3c', '#9b59b6', '#f39c12']

# Collect all data first to determine y-axis limits
all_or_lower = []
all_or_upper = []

for idx, (sib_term, sib_label) in enumerate(zip(sib_terms, sib_labels)):
    odds_ratios = []
    or_lower = []
    or_upper = []
    p_values = []

    for disease in selected_diseases:
        disease_data = df[(df["disease"] == disease) & (df["term"] == sib_term)]
        if len(disease_data) > 0:
            odds_ratios.append(disease_data.iloc[0]["odds_ratio"])
            or_lower.append(disease_data.iloc[0]["or_lower_95"])
            or_upper.append(disease_data.iloc[0]["or_upper_95"])
            p_values.append(disease_data.iloc[0]["p_value"])
        else:
            odds_ratios.append(np.nan)
            or_lower.append(np.nan)
            or_upper.append(np.nan)
            p_values.append(1.0)

    odds_ratios = np.array(odds_ratios)
    or_lower = np.array(or_lower)
    or_upper = np.array(or_upper)
    p_values = np.array(p_values)

    # Store for y-axis limit calculation
    all_or_lower.extend(or_lower[~np.isnan(or_lower)])
    all_or_upper.extend(or_upper[~np.isnan(or_upper)])

    # Calculate error bars
    yerr_lower = odds_ratios - or_lower
    yerr_upper = or_upper - odds_ratios

    # Plot horizontal lines at OR values with error bars
    positions = x_pos + (idx - 1.5) * bar_width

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
                     label=sib_label if i == 0 else '', zorder=4)

# Add alternating background colors for each disease
for i in range(len(selected_diseases)):
    if i % 2 == 0:  # Even indices get light grey background
        ax.axvspan(i - 0.5, i + 0.5, facecolor='lightgrey', alpha=0.2, zorder=0)

# Add horizontal line at OR=1
ax.axhline(y=1, color='black', linestyle='--', linewidth=2, alpha=0.7, label='No effect (OR=1)', zorder=1)

# Format x-axis
disease_labels = [dis2name.get(dis, dis.replace('_', ' ')) for dis in selected_diseases]
ax.set_xticks(x_pos)
ax.set_xticklabels(disease_labels, rotation=45, ha='right', fontsize=8)

# Labels and formatting
ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
ax.set_ylabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
ax.set_title('Sibling Birth Order Effects on Disease Risk',
             fontsize=16, fontweight='bold')
ax.set_yscale('log')

# Calculate tight y-axis limits
y_min = np.min(all_or_lower) * 0.9
y_max = np.max(all_or_upper) * 1.1

# Add detailed grid
ax.grid(True, which='major', axis='y', linestyle='-', alpha=0.4, linewidth=0.8)
ax.grid(True, which='minor', axis='y', linestyle=':', alpha=0.2, linewidth=0.5)
ax.grid(True, which='major', axis='x', linestyle='-', alpha=0.2, linewidth=0.5)

# Set y-axis limits and ticks
ax.set_ylim([y_min, y_max])

# Add explicit OR value ticks for easier reading
from matplotlib.ticker import LogLocator
ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

ax.legend(loc='upper left', fontsize=10)

plt.tight_layout()
plt.savefig("sib_number_comparison.pdf", dpi=300, bbox_inches='tight')
print("Saved: sib_number_comparison.pdf")
plt.close()

print(f"\nProcessed {len(selected_diseases)} diseases with significant sibling number effects")

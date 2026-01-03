import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Sex term
sex_term = "sexMale"
sex_label = "Male (vs Female)"

# Get unique diseases
diseases = sorted(df["disease"].unique())

print(f"Total diseases: {len(diseases)}")

# Filter to diseases with sex data
diseases_with_sex = []
for disease in diseases:
    disease_data = df[(df["disease"] == disease) & (df["term"] == sex_term)]
    if len(disease_data) > 0:
        diseases_with_sex.append(disease)

print(f"Diseases with sex data: {len(diseases_with_sex)}")

# === PLOT 1: All diseases ===
fig, ax = plt.subplots(1, 1, figsize=(14, 10))

# Filter data for sex term
sex_data = df[df["term"] == sex_term].copy()
sex_data = sex_data.set_index("disease")

# Sort by odds ratio (descending to show highest risk first)
sex_data = sex_data.sort_values("odds_ratio", ascending=False)

diseases_in_plot = sex_data.index.tolist()
odds_ratios = sex_data["odds_ratio"].values
or_lower = sex_data["or_lower_95"].values
or_upper = sex_data["or_upper_95"].values
p_values = sex_data["p_value"].values

# Calculate error bars
yerr_lower = odds_ratios - or_lower
yerr_upper = or_upper - odds_ratios

# X positions
x_pos = np.arange(len(diseases_in_plot))

# Color by significance and direction
colors = []
for or_val, or_l, or_u, p in zip(odds_ratios, or_lower, or_upper, p_values):
    if or_u < 1 and p < 0.05:  # Lower risk in males, significant
        colors.append('green')
    elif or_l > 1 and p < 0.05:  # Higher risk in males, significant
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
ax.set_title(sex_label, fontsize=16, fontweight='bold')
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

filename = "sex_effects_all_diseases.pdf"
plt.savefig(filename, dpi=300, bbox_inches='tight')
print(f"Saved: {filename}")
plt.close()

# === PLOT 2: Significant effects only ===
print("\nGenerating plot for significant effects only...")

# Select diseases with significant sex effects
significant_diseases = []
for disease in diseases_with_sex:
    disease_data = df[(df["disease"] == disease) & (df["term"] == sex_term)]
    if len(disease_data) > 0:
        row = disease_data.iloc[0]
        if row["p_value"] < 0.05 and (row["or_upper_95"] < 1 or row["or_lower_95"] > 1):
            significant_diseases.append(disease)

significant_diseases = sorted(set(significant_diseases))

fig, ax = plt.subplots(figsize=(18, 10))

# Get data for significant diseases
sig_data = sex_data.loc[significant_diseases]
sig_data = sig_data.sort_values("odds_ratio", ascending=False)

diseases_in_plot = sig_data.index.tolist()
odds_ratios = sig_data["odds_ratio"].values
or_lower = sig_data["or_lower_95"].values
or_upper = sig_data["or_upper_95"].values
p_values = sig_data["p_value"].values

# Calculate error bars
yerr_lower = odds_ratios - or_lower
yerr_upper = or_upper - odds_ratios

# X positions
x_pos = np.arange(len(diseases_in_plot))

# Color by direction
colors = []
for or_val, or_l, or_u in zip(odds_ratios, or_lower, or_upper):
    if or_u < 1:  # Lower risk in males
        colors.append('green')
    elif or_l > 1:  # Higher risk in males
        colors.append('red')
    else:
        colors.append('gray')

# Add alternating background colors for each disease
for i in range(len(diseases_in_plot)):
    if i % 2 == 0:  # Even indices get light grey background
        ax.axvspan(i - 0.5, i + 0.5, facecolor='lightgrey', alpha=0.2, zorder=0)

# Add horizontal line at OR=1
ax.axhline(y=1, color='black', linestyle='--', linewidth=2, alpha=0.7, label='No effect (OR=1)', zorder=1)

# Plot
ax.scatter(x_pos, odds_ratios, c=colors, s=80, alpha=0.8, edgecolors='black', linewidth=0.5, zorder=4)
ax.errorbar(x_pos, odds_ratios,
            yerr=[yerr_lower, yerr_upper],
            fmt='none', ecolor='darkgray', capsize=4, capthick=1.5,
            linewidth=1.5, alpha=0.7, zorder=3)

# Format x-axis with disease names
disease_labels = [dis2name.get(dis, dis.replace('_', ' ')) for dis in diseases_in_plot]
ax.set_xticks(x_pos)
ax.set_xticklabels(disease_labels, rotation=45, ha='right', fontsize=9)

# Labels and title
ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
ax.set_ylabel('Odds Ratio (log scale)', fontsize=14, fontweight='bold')
ax.set_title('Sex Effects on Disease Risk: Male vs Female (Significant Effects Only)',
             fontsize=16, fontweight='bold')
ax.set_yscale('log')

# Calculate tight y-axis limits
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

# Add legend for colors
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='red', alpha=0.8, label='Higher risk in males'),
    Patch(facecolor='green', alpha=0.8, label='Lower risk in males'),
    ax.lines[0]  # The OR=1 line
]
ax.legend(handles=legend_elements, loc='upper left', fontsize=11)

plt.tight_layout()
plt.savefig("sex_effects_significant.pdf", dpi=300, bbox_inches='tight')
print("Saved: sex_effects_significant.pdf")
plt.close()

# Print summary statistics
print(f"\nSummary:")
print(f"  Total diseases analyzed: {len(diseases_with_sex)}")
print(f"  Diseases with significant sex effects: {len(significant_diseases)}")

# Count direction of effects
higher_in_males = sum(1 for d in significant_diseases if sex_data.loc[d, "or_lower_95"] > 1)
lower_in_males = sum(1 for d in significant_diseases if sex_data.loc[d, "or_upper_95"] < 1)

print(f"  Higher risk in males: {higher_in_males}")
print(f"  Lower risk in males: {lower_in_males}")

# Show top 10 with highest male risk
print(f"\nTop 10 diseases with highest risk in males:")
male_risk = sex_data[sex_data.index.isin(significant_diseases)].sort_values("odds_ratio", ascending=False)
for i, (disease, row) in enumerate(male_risk.head(10).iterrows()):
    disease_name = dis2name.get(disease, disease.replace('_', ' '))
    print(f"  {i+1}. {disease_name}: OR = {row['odds_ratio']:.3f} (95% CI: {row['or_lower_95']:.3f}-{row['or_upper_95']:.3f})")

print(f"\nTop 10 diseases with lowest risk in males (highest in females):")
female_risk = sex_data[sex_data.index.isin(significant_diseases)].sort_values("odds_ratio", ascending=True)
for i, (disease, row) in enumerate(female_risk.head(10).iterrows()):
    disease_name = dis2name.get(disease, disease.replace('_', ' '))
    print(f"  {i+1}. {disease_name}: OR = {row['odds_ratio']:.3f} (95% CI: {row['or_lower_95']:.3f}-{row['or_upper_95']:.3f})")

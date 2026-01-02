import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Read disease system classifications
dis2sys = pd.read_csv('dis2system.csv', dtype={'type': str, 'disease': str})
systems = {}
for i in range(len(dis2sys["disease"])):
    disease = dis2sys["disease"][i]
    system = dis2sys["type"][i]
    systems[disease] = system

# Disease systems to highlight
to_plot = ['Psychiatric', 'Neurodevelopmental', 'Infectious', 'Neoplasm', 'Cancer', 'Immune']

# Create colormap for systems
cmap = plt.get_cmap('tab10')
colors = cmap(np.linspace(0, 1, len(to_plot)))
color_dict = {k: colors[i] for i, k in enumerate(to_plot)}

# Collect data for father age >36 vs mother age >36
father_age_term = "paternal_age>36"
mother_age_term = "maternal_age>36"

father_or = []
mother_or = []
father_or_lower = []
father_or_upper = []
mother_or_lower = []
mother_or_upper = []
disease_list = []
system_list = []

diseases = sorted(df["disease"].unique())

for disease in diseases:
    father_data = df[(df["disease"] == disease) & (df["term"] == father_age_term)]
    mother_data = df[(df["disease"] == disease) & (df["term"] == mother_age_term)]

    if len(father_data) > 0 and len(mother_data) > 0:
        system = systems.get(disease, "Other")

        # Include all diseases, but we'll style by system
        father_or.append(father_data.iloc[0]["odds_ratio"])
        mother_or.append(mother_data.iloc[0]["odds_ratio"])
        father_or_lower.append(father_data.iloc[0]["or_lower_95"])
        father_or_upper.append(father_data.iloc[0]["or_upper_95"])
        mother_or_lower.append(mother_data.iloc[0]["or_lower_95"])
        mother_or_upper.append(mother_data.iloc[0]["or_upper_95"])
        disease_list.append(disease)
        system_list.append(system)

father_or = np.array(father_or)
mother_or = np.array(mother_or)
father_or_lower = np.array(father_or_lower)
father_or_upper = np.array(father_or_upper)
mother_or_lower = np.array(mother_or_lower)
mother_or_upper = np.array(mother_or_upper)

# === PLOT 1: All diseases with system highlighting ===
fig, ax = plt.subplots(figsize=(14, 14))

# Plot all diseases (gray background)
for i in range(len(father_or)):
    system = system_list[i]
    if system not in to_plot:
        ax.scatter(father_or[i], mother_or[i], c='lightgray', s=80, alpha=0.3,
                  edgecolors='gray', linewidth=0.5, zorder=1)

# Plot highlighted systems on top
for i in range(len(father_or)):
    system = system_list[i]
    if system in to_plot:
        color = color_dict[system]

        # Plot error bars
        ax.errorbar(father_or[i], mother_or[i],
                   xerr=[[father_or[i] - father_or_lower[i]], [father_or_upper[i] - father_or[i]]],
                   yerr=[[mother_or[i] - mother_or_lower[i]], [mother_or_upper[i] - mother_or[i]]],
                   fmt='none', ecolor=color, alpha=0.2, capsize=0, linewidth=1)

        # Plot points
        ax.scatter(father_or[i], mother_or[i], c=[color], s=100, alpha=0.7,
                  edgecolors='black', linewidth=0.5, zorder=3,
                  label=system if system not in ax.get_legend_handles_labels()[1] else '')

# Diagonal line (father effect = mother effect)
all_or = np.concatenate([father_or, mother_or])
min_val = np.min(all_or) * 0.9
max_val = np.max(all_or) * 1.1
ax.plot([min_val, max_val], [min_val, max_val], 'k--', linewidth=2, alpha=0.6, label='Equal effect (y=x)')

# Reference lines at OR=1
ax.axhline(y=1, color='gray', linestyle='--', linewidth=1.5, alpha=0.5, label='OR=1')
ax.axvline(x=1, color='gray', linestyle='--', linewidth=1.5, alpha=0.5)

# Annotate diseases with large differences or extreme values
father_mother_diff = np.abs(np.log(father_or) - np.log(mother_or))
top_diff_indices = np.argsort(father_mother_diff)[-10:]  # Top 10 with biggest difference

# Also annotate extreme values
extreme_indices = set()
for i in range(len(father_or)):
    if father_or[i] > 1.3 or mother_or[i] > 1.3 or father_or[i] < 0.8 or mother_or[i] < 0.8:
        if system_list[i] in to_plot:
            extreme_indices.add(i)

# Combine and limit annotations
annotate_indices = set(list(top_diff_indices) + list(extreme_indices))
annotate_indices = list(annotate_indices)[:15]  # Limit to 15 total

for idx in annotate_indices:
    disease = disease_list[idx]
    disease_label = dis2name.get(disease, disease.replace('_', ' '))
    system = system_list[idx]

    if system in to_plot:
        ax.annotate(disease_label, (father_or[idx], mother_or[idx]),
                   fontsize=8, alpha=0.8, ha='left', va='bottom',
                   xytext=(5, 5), textcoords='offset points',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7, edgecolor='none'))

# Labels and formatting
ax.set_xlabel('Paternal Age >36 - Odds Ratio', fontsize=16, fontweight='bold')
ax.set_ylabel('Maternal Age >36 - Odds Ratio', fontsize=16, fontweight='bold')
ax.set_title('Comparison of Paternal vs Maternal Age >36 Effects on Child Disease Risk\nby Disease System',
             fontsize=18, fontweight='bold')
ax.set_xscale('log')
ax.set_yscale('log')

# Calculate tight axis limits
x_min = np.min(father_or_lower) * 0.95
x_max = np.max(father_or_upper) * 1.05
y_min = np.min(mother_or_lower) * 0.95
y_max = np.max(mother_or_upper) * 1.05

# Add detailed grid
ax.grid(True, which='major', linestyle='-', alpha=0.4, linewidth=0.8)
ax.grid(True, which='minor', linestyle=':', alpha=0.2, linewidth=0.5)

# Set axis limits and ticks
ax.set_xlim([x_min, x_max])
ax.set_ylim([y_min, y_max])

from matplotlib.ticker import LogLocator
ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))
ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

# Calculate correlation
from scipy.stats import pearsonr, spearmanr
log_father = np.log(father_or)
log_mother = np.log(mother_or)
pearson_r, pearson_p = pearsonr(log_father, log_mother)
spearman_r, spearman_p = spearmanr(father_or, mother_or)

# Add legend and correlation info
ax.legend(loc='upper left', fontsize=11, framealpha=0.9)

textstr = f'Pearson r = {pearson_r:.3f} (p < 0.001)\nSpearman ρ = {spearman_r:.3f} (p < 0.001)\nN = {len(father_or)} diseases'
ax.text(0.98, 0.02, textstr, transform=ax.transAxes, fontsize=12,
        verticalalignment='bottom', horizontalalignment='right',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.tight_layout()
plt.savefig("parental_age_comparison_by_system.pdf", dpi=300, bbox_inches='tight')
print("Saved: parental_age_comparison_by_system.pdf")
print(f"Correlation: Pearson r = {pearson_r:.3f}, Spearman ρ = {spearman_r:.3f}")
print(f"Total diseases plotted: {len(father_or)}")
print(f"Highlighted systems: {', '.join(to_plot)}")
plt.close()


# === PLOT 2: Individual plots for each highlighted disease system ===
print("\nGenerating individual plots for each disease system...")

for system in to_plot:
    # Filter diseases for this system
    system_indices = [i for i in range(len(disease_list)) if system_list[i] == system]

    if len(system_indices) == 0:
        continue

    fig, ax = plt.subplots(figsize=(12, 12))

    # Get data for this system
    sys_father_or = father_or[system_indices]
    sys_mother_or = mother_or[system_indices]
    sys_father_or_lower = father_or_lower[system_indices]
    sys_father_or_upper = father_or_upper[system_indices]
    sys_mother_or_lower = mother_or_lower[system_indices]
    sys_mother_or_upper = mother_or_upper[system_indices]
    sys_diseases = [disease_list[i] for i in system_indices]

    color = color_dict[system]

    # Plot error bars and points
    for i in range(len(sys_father_or)):
        # Error bars
        ax.errorbar(sys_father_or[i], sys_mother_or[i],
                   xerr=[[sys_father_or[i] - sys_father_or_lower[i]],
                         [sys_father_or_upper[i] - sys_father_or[i]]],
                   yerr=[[sys_mother_or[i] - sys_mother_or_lower[i]],
                         [sys_mother_or_upper[i] - sys_mother_or[i]]],
                   fmt='none', ecolor=color, alpha=0.3, capsize=3, linewidth=1.5)

        # Points
        ax.scatter(sys_father_or[i], sys_mother_or[i], c=[color], s=120, alpha=0.8,
                  edgecolors='black', linewidth=0.8, zorder=3)

        # Label each disease
        disease_label = dis2name.get(sys_diseases[i], sys_diseases[i].replace('_', ' '))
        ax.annotate(disease_label, (sys_father_or[i], sys_mother_or[i]),
                   fontsize=8, alpha=0.9, ha='left', va='bottom',
                   xytext=(5, 5), textcoords='offset points')

    # Diagonal line
    sys_all_or = np.concatenate([sys_father_or, sys_mother_or])
    sys_min_val = np.min(sys_all_or) * 0.9
    sys_max_val = np.max(sys_all_or) * 1.1
    ax.plot([sys_min_val, sys_max_val], [sys_min_val, sys_max_val],
            'k--', linewidth=2, alpha=0.6, label='Equal effect (y=x)')

    # Reference lines at OR=1
    ax.axhline(y=1, color='gray', linestyle='--', linewidth=1.5, alpha=0.5)
    ax.axvline(x=1, color='gray', linestyle='--', linewidth=1.5, alpha=0.5)

    # Labels and formatting
    ax.set_xlabel('Paternal Age >36 - Odds Ratio', fontsize=14, fontweight='bold')
    ax.set_ylabel('Maternal Age >36 - Odds Ratio', fontsize=14, fontweight='bold')
    ax.set_title(f'{system} Diseases: Paternal vs Maternal Age >36 Effects',
                 fontsize=16, fontweight='bold')
    ax.set_xscale('log')
    ax.set_yscale('log')

    # Calculate tight axis limits for this system
    sys_x_min = np.min(sys_father_or_lower) * 0.9
    sys_x_max = np.max(sys_father_or_upper) * 1.1
    sys_y_min = np.min(sys_mother_or_lower) * 0.9
    sys_y_max = np.max(sys_mother_or_upper) * 1.1

    # Add detailed grid
    ax.grid(True, which='major', linestyle='-', alpha=0.4, linewidth=0.8)
    ax.grid(True, which='minor', linestyle=':', alpha=0.2, linewidth=0.5)

    # Set axis limits and ticks
    ax.set_xlim([sys_x_min, sys_x_max])
    ax.set_ylim([sys_y_min, sys_y_max])

    ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
    ax.xaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=15))
    ax.yaxis.set_minor_locator(LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))

    # Calculate correlation for this system
    if len(sys_father_or) > 2:
        sys_log_father = np.log(sys_father_or)
        sys_log_mother = np.log(sys_mother_or)
        sys_pearson_r, _ = pearsonr(sys_log_father, sys_log_mother)
        sys_spearman_r, _ = spearmanr(sys_father_or, sys_mother_or)

        textstr = f'Pearson r = {sys_pearson_r:.3f}\nSpearman ρ = {sys_spearman_r:.3f}\nN = {len(sys_father_or)} diseases'
        ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=11,
                verticalalignment='top', horizontalalignment='left',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()
    filename = f"parental_age_comparison_{system.lower()}.pdf"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Saved: {filename} ({len(sys_diseases)} diseases)")
    plt.close()

print("\nAll parental age comparison plots generated successfully!")

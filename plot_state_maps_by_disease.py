import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from dis2name import dis2name
from matplotlib.colors import LogNorm, TwoSlopeNorm
from mpl_toolkits.axes_grid1 import make_axes_locatable
import os

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Read state mapping
state_map = pd.read_csv("state_fips_to_name.csv")
state_num_to_abbrev = {}
for _, row in state_map.iterrows():
    state_num = int(row["state_fips"])
    state_abbrev = row["state_abbr"]
    state_num_to_abbrev[state_num] = state_abbrev

# Load US states shapefile
states = gpd.read_file("./cb_2018_us_state_500k.shp")

# Filter out non-continental US territories if desired
# Keep all for now to show all data
states = states[~states["STUSPS"].isin(["PR", "VI", "GU", "MP", "AS"])]

print("Finding diseases with significant state-specific effects...")

# Get all diseases
diseases = sorted(df["disease"].unique())

# Create output directory
os.makedirs("state_maps", exist_ok=True)

diseases_with_maps = []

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

    # Extract state codes and create state_values dictionary
    state_values = {}
    for _, row in sig_state_data.iterrows():
        term = row["term"]
        state_num = int(term.replace("state", ""))
        state_abbrev = state_num_to_abbrev.get(state_num)

        if state_abbrev:
            state_values[state_abbrev] = row["odds_ratio"]

    # Create DataFrame with state values
    df_values = pd.DataFrame({
        "STUSPS": list(state_values.keys()),
        "OR": list(state_values.values()),
    })

    # Join with geometry
    gdf = states.merge(df_values, on="STUSPS", how="left")

    # Count significant states
    n_sig_states = len(state_values)
    n_increased = sum(1 for v in state_values.values() if v > 1)
    n_decreased = sum(1 for v in state_values.values() if v < 1)

    # Create figure
    fig, ax = plt.subplots(1, 1, figsize=(20, 12))

    # Create colorbar axis
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("bottom", size="3%", pad=0.1)

    # Determine colormap normalization
    or_values = list(state_values.values())
    vmin = min(or_values)
    vmax = max(or_values)

    # Use TwoSlopeNorm centered at 1 for log scale
    if vmin < 1 < vmax:
        # Both increased and decreased risk
        norm = TwoSlopeNorm(vmin=vmin, vcenter=1.0, vmax=vmax)
        cmap = 'RdBu_r'  # Red for high risk, blue for low risk
    elif vmin >= 1:
        # All increased risk
        norm = LogNorm(vmin=vmin, vmax=vmax)
        cmap = 'Reds'
    else:
        # All decreased risk
        norm = LogNorm(vmin=vmin, vmax=vmax)
        cmap = 'Blues_r'

    # Plot
    gdf.plot(
        column="OR",
        cmap=cmap,
        linewidth=0.8,
        ax=ax,
        edgecolor="black",
        legend=False,
        missing_kwds={
            "color": "lightgray",
            "edgecolor": "black",
            "linewidth": 0.8,
            "label": "Not significant or no data"
        },
        norm=norm
    )

    # Add state labels for significant states
    for state_abbrev, or_val in state_values.items():
        state_geom = gdf[gdf["STUSPS"] == state_abbrev]
        if len(state_geom) > 0:
            centroid = state_geom.geometry.centroid.iloc[0]
            ax.text(centroid.x, centroid.y, f"{or_val:.2f}",
                   fontsize=8, ha='center', va='center',
                   fontweight='bold', color='black',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7, edgecolor='none'))

    # Add manual colorbar
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = plt.colorbar(sm, cax=cax, orientation='horizontal')
    cbar.set_label('Odds Ratio (log scale)', fontsize=14, fontweight='bold')

    # Set axis properties
    ax.set_axis_off()

    # Title with disease name and summary
    disease_label = dis2name.get(disease, disease.replace('_', ' '))
    title = f"{disease_label}\nState-Specific Risk (n={n_sig_states} states: {n_increased} increased, {n_decreased} decreased)"
    ax.set_title(title, fontsize=18, fontweight='bold', pad=20)

    # Zoom to continental US
    xmin, ymin, xmax, ymax = gdf.total_bounds
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    plt.tight_layout()

    # Save
    filename = f"state_maps/{disease}_state_map.pdf"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Saved: {filename} ({n_sig_states} states)")
    plt.close()

    diseases_with_maps.append({
        "disease": disease,
        "n_states": n_sig_states,
        "n_increased": n_increased,
        "n_decreased": n_decreased
    })

# Create summary
summary_df = pd.DataFrame(diseases_with_maps)
summary_df = summary_df.sort_values("n_states", ascending=False)

print(f"\n{'='*80}")
print(f"Summary:")
print(f"  - Generated {len(diseases_with_maps)} state maps")
print(f"  - Maps saved to: state_maps/")
print(f"\nTop 10 diseases by number of states with significant effects:")
print(summary_df.head(10).to_string(index=False))
print(f"{'='*80}")

# Save summary
summary_df.to_csv("state_maps_summary.csv", index=False)
print("\nSaved: state_maps_summary.csv")

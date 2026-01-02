import pandas as pd
import plotly.graph_objects as go
import numpy as np
from dis2name import dis2name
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

print("Finding diseases with significant state-specific effects...")

# Get all diseases
diseases = sorted(df["disease"].unique())

# Create output directory
os.makedirs("state_maps_plotly", exist_ok=True)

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

    # Extract state codes and create state_values lists
    state_codes = []
    state_or = []
    state_labels = []

    for _, row in sig_state_data.iterrows():
        term = row["term"]
        state_num = int(term.replace("state", ""))
        state_abbrev = state_num_to_abbrev.get(state_num)

        if state_abbrev:
            state_codes.append(state_abbrev)
            or_val = row["odds_ratio"]
            state_or.append(or_val)
            state_labels.append(f"{state_abbrev}<br>OR: {or_val:.3f}")

    # Count significant states
    n_sig_states = len(state_codes)
    n_increased = sum(1 for v in state_or if v > 1)
    n_decreased = sum(1 for v in state_or if v < 1)

    # Determine color scale based on data
    or_min = min(state_or)
    or_max = max(state_or)

    # Use log scale for color mapping
    log_or = [np.log10(v) for v in state_or]
    log_min = np.log10(or_min)
    log_max = np.log10(or_max)

    # Determine colorscale
    if or_min < 1 < or_max:
        # Both increased and decreased risk - use diverging colorscale centered at 1
        colorscale = 'RdBu_r'
        # Calculate midpoint in log space
        log_mid = 0  # log10(1) = 0
        zmid = log_mid
    elif or_min >= 1:
        # All increased risk
        colorscale = 'Reds'
        zmid = None
    else:
        # All decreased risk
        colorscale = 'Blues_r'
        zmid = None

    # Create figure
    fig = go.Figure(data=go.Choropleth(
        locations=state_codes,
        z=log_or,  # Use log scale
        locationmode='USA-states',
        colorscale=colorscale,
        zmid=zmid,
        text=state_labels,
        hovertemplate='<b>%{text}</b><extra></extra>',
        colorbar=dict(
            title=dict(
                text="Odds Ratio<br>(log scale)",
                font=dict(size=18)
            ),
            tickmode='array',
            tickvals=[np.log10(0.5), np.log10(0.7), 0, np.log10(1.5), np.log10(2.0), np.log10(3.0)],
            ticktext=['0.5', '0.7', '1.0', '1.5', '2.0', '3.0'],
            tickfont=dict(size=16),
            len=0.75,
            thickness=35,
            x=1.02,
            xanchor='left',
            orientation='v'
        ),
        marker_line_color='black',
        marker_line_width=0.8,
    ))

    # Update layout
    disease_label = dis2name.get(disease, disease.replace('_', ' '))
    title = f"{disease_label}<br>State-Specific Risk (n={n_sig_states}: {n_increased}↑ {n_decreased}↓)"

    fig.update_layout(
        title=dict(
            text=title,
            x=0.42,
            xanchor='center',
            font=dict(size=24, family='Arial, sans-serif', color='black')
        ),
        geo=dict(
            scope='usa',
            projection=go.layout.geo.Projection(type='albers usa'),
            showlakes=False,
            lakecolor='rgb(255, 255, 255)',
            bgcolor='rgba(0,0,0,0)',
            domain=dict(x=[0, 0.88], y=[0, 1])
        ),
        width=2000,
        height=1100,
        margin=dict(l=40, r=250, t=150, b=40),
        paper_bgcolor='white',
        plot_bgcolor='white',
    )

    # Save as PDF
    filename = f"state_maps_plotly/{disease}_state_map.pdf"
    fig.write_image(filename, format='pdf')
    print(f"Saved: {filename} ({n_sig_states} states)")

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
print(f"  - Maps saved to: state_maps_plotly/")
print(f"\nTop 10 diseases by number of states with significant effects:")
print(summary_df.head(10).to_string(index=False))
print(f"{'='*80}")

# Save summary
summary_df.to_csv("state_maps_plotly_summary.csv", index=False)
print("\nSaved: state_maps_plotly_summary.csv")

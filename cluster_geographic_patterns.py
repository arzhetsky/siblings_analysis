import pandas as pd
import numpy as np
import plotly.graph_objects as go
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import pdist, squareform
from sklearn.preprocessing import StandardScaler
from dis2name import dis2name
import os

print("Loading data...")

# Read the results data
df = pd.read_csv("confounders_state_fixed_effects_results.csv",
                 dtype={"disease": str, "term": str, "estimate": float,
                        "std_error": float, "z_value": float, "p_value": float,
                        "odds_ratio": float, "or_lower_95": float, "or_upper_95": float})

# Read state mapping
state_map = pd.read_csv("state_fips_to_name.csv")
state_num_to_abbrev = {}
state_num_to_name = {}
for _, row in state_map.iterrows():
    state_num = int(row["state_fips"])
    state_abbrev = row["state_abbr"]
    state_name = row["state_name"]
    state_num_to_abbrev[state_num] = state_abbrev
    state_num_to_name[state_num] = state_name

print("Building disease × state matrix...")

# Get all diseases and state codes
diseases = sorted(df["disease"].unique())
all_state_codes = sorted([f"{i:02d}" for i in state_num_to_abbrev.keys()])

# Build matrix: rows = diseases, columns = states
# Use log(OR) for better clustering (symmetric around 0)
matrix_data = []
disease_list = []

for disease in diseases:
    disease_data = df[df["disease"] == disease]
    state_data = disease_data[disease_data["term"].str.startswith("state")].copy()

    if len(state_data) == 0:
        continue

    # Filter for significant effects only
    sig_state_data = state_data[
        (state_data["or_lower_95"] > 1) | (state_data["or_upper_95"] < 1)
    ].copy()

    if len(sig_state_data) < 5:  # Need at least 5 states for meaningful clustering
        continue

    # Create row for this disease
    row = []
    for state_code in all_state_codes:
        state_term = f"state{state_code}"
        state_row = sig_state_data[sig_state_data["term"] == state_term]

        if len(state_row) > 0:
            or_val = state_row.iloc[0]["odds_ratio"]
            log_or = np.log(or_val)
            row.append(log_or)
        else:
            row.append(np.nan)

    # Only include diseases with at least 30% coverage
    coverage = np.sum(~np.isnan(row)) / len(row)
    if coverage >= 0.3:
        matrix_data.append(row)
        disease_list.append(disease)

matrix = np.array(matrix_data)
print(f"\nMatrix shape: {matrix.shape[0]} diseases × {matrix.shape[1]} states")
print(f"Mean coverage: {np.mean(~np.isnan(matrix)) * 100:.1f}%")

# Impute missing values with row mean (disease-specific average)
for i in range(matrix.shape[0]):
    row_mean = np.nanmean(matrix[i, :])
    matrix[i, np.isnan(matrix[i, :])] = row_mean

# Standardize each disease (z-score normalization)
scaler = StandardScaler()
matrix_scaled = scaler.fit_transform(matrix)

print("\nPerforming hierarchical clustering...")

# Compute distance matrix and linkage
distances = pdist(matrix_scaled, metric='euclidean')
linkage_matrix = linkage(distances, method='ward')

# Create dendrogram to visualize clustering
fig, ax = plt.subplots(figsize=(16, 10))
dendrogram(linkage_matrix, labels=[dis2name.get(d, d.replace('_', ' ')) for d in disease_list],
           leaf_rotation=90, leaf_font_size=8)
ax.set_xlabel('Disease', fontsize=14, fontweight='bold')
ax.set_ylabel('Distance', fontsize=14, fontweight='bold')
ax.set_title('Hierarchical Clustering of Diseases by Geographic Pattern', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig('disease_clustering_dendrogram.pdf', dpi=300, bbox_inches='tight')
print("Saved: disease_clustering_dendrogram.pdf")
plt.close()

# Determine optimal number of clusters (using elbow method and dendrogram inspection)
# We'll try k=5 clusters as a reasonable starting point
n_clusters = 5
clusters = fcluster(linkage_matrix, n_clusters, criterion='maxclust')

print(f"\nIdentified {n_clusters} disease clusters:")
for cluster_id in range(1, n_clusters + 1):
    cluster_diseases = [disease_list[i] for i in range(len(disease_list)) if clusters[i] == cluster_id]
    print(f"\nCluster {cluster_id}: {len(cluster_diseases)} diseases")
    for d in cluster_diseases[:5]:  # Show first 5
        print(f"  - {dis2name.get(d, d.replace('_', ' '))}")
    if len(cluster_diseases) > 5:
        print(f"  ... and {len(cluster_diseases) - 5} more")

# Create output directory
os.makedirs("geographic_clusters", exist_ok=True)

# For each cluster, compute average pattern and create map
print("\nGenerating cluster average maps...")

for cluster_id in range(1, n_clusters + 1):
    cluster_indices = [i for i in range(len(disease_list)) if clusters[i] == cluster_id]
    cluster_diseases = [disease_list[i] for i in cluster_indices]

    # Compute average log(OR) for this cluster across states
    cluster_matrix = matrix[cluster_indices, :]  # Back to log(OR) space
    avg_log_or = np.mean(cluster_matrix, axis=0)

    # Convert back to OR space for visualization
    avg_or = np.exp(avg_log_or)

    # Create state values dictionary
    state_codes = []
    state_or = []
    state_labels = []

    for idx, state_code in enumerate(all_state_codes):
        if not np.isnan(avg_or[idx]):
            state_abbrev = state_num_to_abbrev[int(state_code)]
            state_codes.append(state_abbrev)
            state_or.append(avg_or[idx])
            state_labels.append(f"{state_abbrev}<br>Avg OR: {avg_or[idx]:.3f}")

    # Create plotly map
    log_or = [np.log10(v) for v in state_or]

    # Determine colorscale
    or_min = min(state_or)
    or_max = max(state_or)

    if or_min < 1 < or_max:
        colorscale = 'RdBu_r'
        zmid = 0  # log10(1) = 0
    elif or_min >= 1:
        colorscale = 'Reds'
        zmid = None
    else:
        colorscale = 'Blues_r'
        zmid = None

    fig = go.Figure(data=go.Choropleth(
        locations=state_codes,
        z=log_or,
        locationmode='USA-states',
        colorscale=colorscale,
        zmid=zmid,
        text=state_labels,
        hovertemplate='<b>%{text}</b><extra></extra>',
        colorbar=dict(
            title=dict(
                text="Avg Odds Ratio<br>(log scale)",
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

    # List diseases in this cluster
    cluster_disease_names = [dis2name.get(d, d.replace('_', ' ')) for d in cluster_diseases]
    cluster_summary = f"n={len(cluster_diseases)}"

    # Show up to 3 example diseases in title
    example_diseases = ', '.join(cluster_disease_names[:3])
    if len(cluster_diseases) > 3:
        example_diseases += f" +{len(cluster_diseases)-3} more"

    title = f"Disease Cluster {cluster_id}: Average Geographic Pattern<br>{cluster_summary} diseases (e.g., {example_diseases})"

    fig.update_layout(
        title=dict(
            text=title,
            x=0.42,
            xanchor='center',
            font=dict(size=22, family='Arial, sans-serif', color='black')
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

    filename = f"geographic_clusters/cluster_{cluster_id}_average_pattern.pdf"
    fig.write_image(filename, format='pdf')
    print(f"Saved: {filename}")

# Create cluster membership table
cluster_df = pd.DataFrame({
    'disease': disease_list,
    'disease_name': [dis2name.get(d, d.replace('_', ' ')) for d in disease_list],
    'cluster': clusters
})
cluster_df = cluster_df.sort_values(['cluster', 'disease_name'])
cluster_df.to_csv('geographic_clusters/cluster_membership.csv', index=False)
print("\nSaved: geographic_clusters/cluster_membership.csv")

# Create summary statistics for each cluster
print("\nCluster Summary Statistics:")
summary_data = []
for cluster_id in range(1, n_clusters + 1):
    cluster_indices = [i for i in range(len(disease_list)) if clusters[i] == cluster_id]
    cluster_matrix = matrix[cluster_indices, :]

    # Calculate statistics
    avg_or = np.exp(np.mean(cluster_matrix))
    median_or = np.exp(np.median(cluster_matrix))
    std_or = np.std(np.exp(cluster_matrix))

    # Determine overall trend
    mean_log_or = np.mean(cluster_matrix)
    if mean_log_or > 0.1:
        trend = "Increased risk"
    elif mean_log_or < -0.1:
        trend = "Decreased risk"
    else:
        trend = "Mixed"

    summary_data.append({
        'cluster': cluster_id,
        'n_diseases': len(cluster_indices),
        'avg_OR': avg_or,
        'median_OR': median_or,
        'std_OR': std_or,
        'trend': trend
    })

    print(f"\nCluster {cluster_id}:")
    print(f"  Diseases: {len(cluster_indices)}")
    print(f"  Average OR: {avg_or:.3f}")
    print(f"  Trend: {trend}")

summary_df = pd.DataFrame(summary_data)
summary_df.to_csv('geographic_clusters/cluster_summary.csv', index=False)
print("\nSaved: geographic_clusters/cluster_summary.csv")

print(f"\n{'='*80}")
print("Geographic Pattern Analysis Complete!")
print(f"  - {n_clusters} disease clusters identified")
print(f"  - {len(disease_list)} diseases analyzed")
print(f"  - Average maps saved to: geographic_clusters/")
print(f"  - Dendrogram: disease_clustering_dendrogram.pdf")
print(f"{'='*80}")

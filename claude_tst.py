import plotly.express as px
import pandas as pd
import plotly.graph_objects as go

# Sample data - replace with your own values
data = {
    'state': ['California', 'Texas', 'Florida', 'New York', 'Pennsylvania',
              'Illinois', 'Ohio', 'Georgia', 'North Carolina', 'Michigan',
              'New Jersey', 'Virginia', 'Washington', 'Arizona', 'Massachusetts',
              'Tennessee', 'Indiana', 'Missouri', 'Maryland', 'Wisconsin',
              'Colorado', 'Minnesota', 'South Carolina', 'Alabama', 'Louisiana',
              'Kentucky', 'Oregon', 'Oklahoma', 'Connecticut', 'Utah',
              'Iowa', 'Nevada', 'Arkansas', 'Mississippi', 'Kansas',
              'New Mexico', 'Nebraska', 'West Virginia', 'Idaho', 'Hawaii',
              'New Hampshire', 'Maine', 'Montana', 'Rhode Island', 'Delaware',
              'South Dakota', 'North Dakota', 'Alaska', 'Vermont', 'Wyoming'],
    'value': [39.5, 29.1, 21.5, 19.8, 13.0,
              12.8, 11.8, 10.7, 10.4, 10.0,
              9.3, 8.6, 7.7, 7.2, 7.0,
              6.9, 6.8, 6.2, 6.2, 5.9,
              5.8, 5.7, 5.1, 5.0, 4.6,
              4.5, 4.2, 4.0, 3.6, 3.3,
              3.2, 3.1, 3.0, 3.0, 2.9,
              2.1, 1.9, 1.8, 1.8, 1.4,
              1.4, 1.4, 1.1, 1.1, 1.0,
              0.9, 0.8, 0.7, 0.6, 0.6]
}

df = pd.DataFrame(data)

# Method 1: Using Plotly Express (Easiest)
def plot_with_plotly_express():
    fig = px.choropleth(
        df,
        locations='state',
        locationmode="USA-states",
        color='value',
        color_continuous_scale="Viridis",  # Try: Viridis, Blues, Reds, YlOrRd
        scope="usa",
        title="US States - Color Coded by Value",
        labels={'value': 'Population (M)'}
    )
    
    fig.update_layout(
        geo=dict(
            lakecolor='rgb(255, 255, 255)',
        ),
        title_x=0.5
    )
    
    fig.show()

# Method 2: Using matplotlib with geopandas (more control)
def plot_with_geopandas():
    try:
        import geopandas as gpd
        import matplotlib.pyplot as plt
        from matplotlib.colors import LinearSegmentedColormap
        
        # Read US states shapefile
        url = 'https://raw.githubusercontent.com/PublicaMundi/MappingAPI/master/data/geojson/us-states.json'
        states = gpd.read_file(url)
        
        # Merge data with geometry
        states = states.merge(df, left_on='name', right_on='state', how='left')
        
        # Create figure
        fig, ax = plt.subplots(1, 1, figsize=(15, 10))
        
        # Plot
        states.plot(
            column='value',
            cmap='YlOrRd',
            linewidth=0.8,
            ax=ax,
            edgecolor='0.8',
            legend=True,
            missing_kwds={'color': 'lightgrey'}
        )
        
        ax.axis('off')
        ax.set_title('US States - Color Coded by Value', fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        plt.show()
        
    except ImportError:
        print("geopandas not installed. Install with: pip install geopandas")

# Method 3: Using Plotly Graph Objects with state abbreviations
def plot_with_state_codes():
    # State abbreviations
    state_codes = {
        'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
        'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
        'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID',
        'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS',
        'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
        'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS',
        'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV',
        'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
        'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK',
        'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC',
        'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
        'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV',
        'Wisconsin': 'WI', 'Wyoming': 'WY'
    }
    
    df['code'] = df['state'].map(state_codes)
    
    fig = go.Figure(data=go.Choropleth(
        locations=df['code'],
        z=df['value'].astype(float),
        locationmode='USA-states',
        colorscale='Reds',
        colorbar_title="Value",
        text=df['state'],
        hovertemplate='<b>%{text}</b><br>Value: %{z:.1f}<extra></extra>'
    ))
    
    fig.update_layout(
        title_text='US States - Color Coded Map',
        title_x=0.5,
        geo=dict(
            scope='usa',
            projection=go.layout.geo.Projection(type='albers usa'),
            showlakes=True,
            lakecolor='rgb(255, 255, 255)'
        ),
        width=1200,
        height=700
    )
    
    fig.show()

# Run the visualization
if __name__ == "__main__":
    print("Choose visualization method:")
    print("1. Plotly Express (recommended)")
    print("2. GeoPandas with Matplotlib")
    print("3. Plotly Graph Objects")
    
    # Default: run Plotly Express
    plot_with_plotly_express()
    
    # Uncomment to try other methods:
    plot_with_geopandas()
    plot_with_state_codes()
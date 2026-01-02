import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt

state_num_to_abbrev = {
    1: "AL",   # 01 Alabama
    2: "AK",   # 02 Alaska
    4: "AZ",   # 04 Arizona
    5: "AR",   # 05 Arkansas
    6: "CA",   # 06 California
    8: "CO",   # 08 Colorado
    9: "CT",   # 09 Connecticut
    10: "DE",  # 10 Delaware
    11: "DC",  # 11 District of Columbia
    12: "FL",  # 12 Florida
    13: "GA",  # 13 Georgia
    15: "HI",  # 15 Hawaii
    16: "ID",  # 16 Idaho
    17: "IL",  # 17 Illinois
    18: "IN",  # 18 Indiana
    19: "IA",  # 19 Iowa
    20: "KS",  # 20 Kansas
    21: "KY",  # 21 Kentucky
    22: "LA",  # 22 Louisiana
    23: "ME",  # 23 Maine
    24: "MD",  # 24 Maryland
    25: "MA",  # 25 Massachusetts
    26: "MI",  # 26 Michigan
    27: "MN",  # 27 Minnesota
    28: "MS",  # 28 Mississippi
    29: "MO",  # 29 Missouri
    30: "MT",  # 30 Montana
    31: "NE",  # 31 Nebraska
    32: "NV",  # 32 Nevada
    33: "NH",  # 33 New Hampshire
    34: "NJ",  # 34 New Jersey
    35: "NM",  # 35 New Mexico
    36: "NY",  # 36 New York
    37: "NC",  # 37 North Carolina
    38: "ND",  # 38 North Dakota
    39: "OH",  # 39 Ohio
    40: "OK",  # 40 Oklahoma
    41: "OR",  # 41 Oregon
    42: "PA",  # 42 Pennsylvania
    44: "RI",  # 44 Rhode Island
    45: "SC",  # 45 South Carolina
    46: "SD",  # 46 South Dakota
    47: "TN",  # 47 Tennessee
    48: "TX",  # 48 Texas
    49: "UT",  # 49 Utah
    50: "VT",  # 50 Vermont
    51: "VA",  # 51 Virginia
    53: "WA",  # 53 Washington
    54: "WV",  # 54 West Virginia
    55: "WI",  # 55 Wisconsin
    56: "WY"  # 56 Wyoming
}
from matplotlib.colors import LogNorm
from mpl_toolkits.axes_grid1 import make_axes_locatable

import pandas as pd
# Load US states shapefile (e.g. Census cartographic boundary)
states = gpd.read_file("./cb_2018_us_state_500k.shp")  # path to your shapefile
# 1) Load Census county shapefile (all US counties)
# e.g. cartographic boundary file from Census (cb_2018_us_county_500k.shp)
counties = gpd.read_file("./cb_2018_us_county_500k.shp")  # has STATEFP, COUNTYFP, GEOID, geometry, etc.[web:99][web:103]


dis_list = ["ADHD","Autism","Allergic_Rhinitis", "Asthma", "Epilepsy","Learning_Disability"]

data_s = pd.read_csv("confounders_state_fixed_effects_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})

data_c = pd.read_csv("confounders_county_cluster_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})

all_dis = sorted(data_s["disease"].unique())
for dis in dis_list:
    print(dis)
    df_dis_s = data_s[data_s["disease"]==dis]
    state_values = {}
    for i,row in df_dis_s.iterrows():
        term = row["term"]
        if term.startswith("state"):
            state_num = int(term.split("state")[-1])
            state_abbrev = state_num_to_abbrev.get(state_num)
            if state_abbrev:
                state_values[state_abbrev] = row["odds_ratio"]
    


    fig, ax = plt.subplots(1, 1, figsize=(20, 20))
  
    divider = make_axes_locatable(ax)

    cax = divider.append_axes("bottom", size="5%", pad=0.1)
    state_values = {}
    for i,row in df_dis_s.iterrows():
        term = row["term"]
        if term.startswith("state"):
            state_num = int(term.split("state")[-1])
            state_abbrev = state_num_to_abbrev.get(state_num)
            if state_abbrev:
                state_values[state_abbrev] = row["odds_ratio"]
    df = pd.DataFrame({
        "STUSPS": list(state_values.keys()),
        "value": list(state_values.values()),
    })

    # Join statistics onto geometry
    gdf = states.merge(df, on="STUSPS", how="left")

    # Optional: drop non‑state areas (e.g., Puerto Rico)
    gdf = gdf[~gdf["STUSPS"].isin(["PR"])]

   
    gdf.plot(
        column="value",
        cmap="viridis",
        legend=True,
        legend_kwds={"label": "Odds Ratio", "orientation": "vertical"},
        edgecolor="white",
        linewidth=0.5,
        norm=LogNorm(vmin=gdf["value"].min(), vmax=gdf["value"].max()),
        ax=ax,
        cax=cax
    )
    # Example: zoom using total bounds of a subset (area of interest)
    xmin, ymin, xmax, ymax = gdf.total_bounds
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    ax.set_axis_off()
    ax.set_title(dis.replace('_',' '), fontsize=14)
    #plt.tight_layout()
    #plt.show()
    plt.savefig(f"{dis}_state_odds_ratio_map.pdf")
    plt.close()
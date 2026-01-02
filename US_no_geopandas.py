import pandas as pd
import plotly.express as px
import numpy as np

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

dis_list = ["ADHD","Autism","Allergic_Rhinitis", "Asthma", "Epilepsy","Learning_Disability"]

data_s = pd.read_csv("confounders_state_fixed_effects_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})

all_dis = sorted(data_s["disease"].unique())
for dis in dis_list:
    #print(dis)
    df_dis_s = data_s[data_s["disease"]==dis]
    state_values = {}
    
    for i,row in df_dis_s.iterrows():
        term = row["term"]
        if term.startswith("state"):
            state_num = int(term.split("state")[-1])
            state_abbrev = state_num_to_abbrev.get(state_num)
            if state_abbrev:
                state_values[state_abbrev] = row["odds_ratio"]
    state_values["AL"]=1.  # Alabama baseline        
    
    min_val = min(state_values.values())
    max_val = max(state_values.values())    
    print(min_val,max_val)
    
    
    df = pd.DataFrame({
        "states": list(state_values.keys()),
        "value": list(state_values.values()),
    })
    print(df)

    fig = px.choropleth(
    df,
    locations="states",
    locationmode="USA-states",
    color=np.log10(df["value"]), 
    range_color=[np.log10(min_val), np.log10(max_val)],
    scope="usa",
    color_continuous_scale="Viridis",
    labels={"value": "OR"},
    title=dis.replace('_',' ')
    )
    fig.update_layout(
        coloraxis_colorbar=dict(
        title='OR',
        tickvals=[0., 1., 2., 3.],
        ticktext=['1', '10', '100', '1000']
    )
    )
    fig.show()
    


    fig.write_image(f"{dis}_state_odds_ratio_map.pdf")


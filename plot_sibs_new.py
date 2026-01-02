import pandas as pd
from copy import deepcopy

df = pd.read_csv("confounders_state_fixed_effects_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})

#print(df)
to_plot=["sexMale","sib_numberYounger","gap4-6","gap7-10","gap>10","paternal_age26-36","paternal_age>36",\
    "maternal_age26-36","maternal_age>36","father_has_psychiatric","mother_has_psychiatric",\
    "father_has_psychiatric:mother_has_psychiatric","urbanization_groupSuburban","urbanization_groupUrban","sib_numberYounger:gap4-6",\
    "sib_numberYounger:gap7-10","sib_numberYounger:gap>10"]

labels = []
for fact in to_plot:
    labels.append(fact.replace("_"," ").replace(">"," > ").replace(":"," & "))  

import matplotlib.pyplot as plt
import numpy as np  
import seaborn as sns
import math

for i in range(len(df['Disease'])):
    disease = df['Disease'][i]
    print(disease)
    plt.figure(figsize=(8,6))
    y = []
    y_l = []
    y_u = []
    x = []
    for j in range(len(to_plot)):
        x.append(j+1)
        factor = to_plot[j]
        y.append(df[factor+"_OR"][i])
        y_l.append(df[factor+"_OR"][i]-df[factor+"_ORL_CI95"][i])
        y_u.append(df[factor+"_ORU_CI95"][i]-df[factor+"_OR"][i])

    yerr = np.array([y_l, y_u])
    plt.xticks(ticks=x, labels=labels, rotation=45, ha='right')
    plt.errorbar(x, y, yerr=yerr, fmt='.', ecolor='r', capthick=2)
    plt.axhline(y=1, color='gray', linestyle='--')
    plt.ylabel("Odds Ratio")
    plt.title(f"Effects of confounders on {disease.replace('_',' ')}")
    plt.grid(True, axis="y", ls="--", linewidth=0.25)
    plt.savefig(f"{disease}.pdf")
    plt.close()
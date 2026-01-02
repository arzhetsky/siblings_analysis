import pandas as pd
import matplotlib as mpl
mpl.rcParams["text.usetex"] = True  # use full LaTeX
mpl.rcParams["font.family"] = "serif"


data_s = pd.read_csv("confounders_state_fixed_effects_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})
data_c = pd.read_csv("confounders_county_cluster_results.csv",dtype={"disease":str,"term":str,\
        "estimate":float,"std_error":float,"z_value":float,"p_value":float,"odds_ratio":float,\
        "or_lower_95":float,"or_upper_95":float})   

to_plot=["sexMale","sib_numberYounger","gap4-6","gap7-10","gap>10","paternal_age26-36","paternal_age>36",\
    "maternal_age26-36","maternal_age>36","father_has_psychiatric","mother_has_psychiatric",\
    "father_has_psychiatric:mother_has_psychiatric","urbanization_groupSuburban","urbanization_groupUrban","sib_numberYounger:gap4-6",\
    "sib_numberYounger:gap7-10","sib_numberYounger:gap>10"]
x =[]
y = []
c = {}
s = {}
for i in range(len(data_s['disease'])):
    dis = data_s['disease'][i]
    if data_s['term'][i] in to_plot:
        s[(dis,data_s['term'][i])] = data_s['odds_ratio'][i]
for i in range(len(data_c['disease'])):
    dis = data_c['disease'][i]
    if data_c['term'][i] in to_plot:
        c[(dis,data_c['term'][i])] = data_c['odds_ratio'][i]    

for dis in sorted(data_s['disease'].unique()):
    for term in to_plot:
        if (dis,term) in s and (dis,term) in c:
            x.append( s[(dis,term)] )
            y.append( c[(dis,term)] )


import matplotlib.pyplot as plt

plt.figure(figsize=(8,8))
correlation = pd.Series(x).corr(pd.Series(y), method='pearson')
#print(f"Pearson correlation between state and county cluster odds ratios: {correlation:.4f}")   
plt.xscale('log')
plt.yscale('log')
plt.xlabel('State OR',fontdict={'size':16})
plt.ylabel('County Cluster OR',fontdict={'size':16})
plt.title(f"Pearson's $r$ = {correlation:.3f}",fontsize=20) 
plt.grid(True, which="both", ls="--", linewidth=0.25)
plt.axhline(y=1, color='gray', linestyle='--')
plt.axvline(x=1, color='gray', linestyle='--')
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)
plt.scatter(x, y, alpha=0.25)
plt.plot([0.001, 10], [0.001, 10], color='red', linestyle='--', label='$y=x$')
plt.legend(fontsize=16)
plt.tight_layout()
plt.savefig("state_vs_county_cluster_odds_ratios.pdf")
plt.close()


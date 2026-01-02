import pandas as pd
import matplotlib.pyplot as plt
from dis2name import dis2name
from matplotlib.colors import to_hex

labels = ['Psychiatric','Neurodevelopmental', 'Musculoskeletal', \
          'Dermatologic', 'Hematologic', 'Endocrine', \
          'Ophthalmic', 'Congenital', 'Infectious', \
            'Immune', 'Neurologic', 'Cardiovascular', \
                'Digestive', 'Respiratory',  'Obstetrics', \
                    'Hepatic', 'Metabolic', 'Genitourinary', \
                        'Ear','Renal','Neoplasm', 'Cancer','Other']

to_plot= ['Psychiatric','Neurodevelopmental', 'Infectious','Neoplasm', 'Cancer','Immune']

cmap = plt.get_cmap('jet')
import numpy as np
colors = cmap(np.linspace(0, 1, len(to_plot)))

# Create dictionary mapping keys to rgba colors (each is an array of 4 floats)
color_dict = {k: colors[i] for i, k in enumerate(to_plot)}

dat = pd.read_csv('dis2system.csv',dtype={'type':str,'disease':str})
systems = {}
for i in range(len(dat["disease"])):
    disease = dat["disease"][i]
    system = dat["type"][i]
    systems[disease] = system

infile = "confounders_state_fixed_effects_results.csv"
#infile = "all_diseases_cancer.csv"
#infile = "all_diseases_infectious.csv"
#infile = "all_diseases_immune.csv"
df = pd.read_csv(infile,dtype={"disease":str,"term":str,"estimate":float,"odds_ratio":float,\
                   "or_lower_95":float,"or_upper_95":float,"p_value":float})


x = []
y = []
x_err = []
y_err = []
colors = []


x_term = "paternal_age>36"
x_term = "father_has_psychiatric"
#x_term = "father_has_immune"

y_term = "maternal_age>36"
y_term = "mother_has_psychiatric"

#y_term = "mother_has_immune"
x_ci = []
y_ci = []

used_systems = []
all_systems = []
for i in range(len(df["disease"])):
    disease = df["disease"][i]
    term = df["term"][i]
    system = systems.get(disease,"Other")
    if system in to_plot:
        # "odds_ratio":float,\
        #            "or_lower_95":float,"or_upper_95":float,"p_value":float
        if term == x_term:
            system = systems.get(disease,"Other")
            all_systems.append(system)
            x.append(df["odds_ratio"][i])
            x_ci.append((df[ "or_lower_95"][i],df["or_upper_95"][i]))
            x_err.append((df["or_upper_95"][i]-df[ "or_lower_95"][i])/2.) 
            c = to_hex(color_dict.get(system,(0.5,0.5,0.5))[0:3])
            colors.append(c)
        elif term == y_term:
            y.append(df["odds_ratio"][i])
            y_err.append((df["or_upper_95"][i]-df["or_lower_95"][i])/2.)
            y_ci.append((df["or_lower_95"][i],df["or_upper_95"][i]))

x_min = min([min(x),min(min(x_ci))])
x_max = max([max(x),max(max(x_ci))])

y_min = min([min(y),min(min(y_ci))])
y_max = max([max(y),max(max(y_ci))])

print(len(x),len(y),len(colors),len(x_err),len(y_err))

import matplotlib.pyplot as plt

plt.figure(figsize=(8,8))
ax = plt.gca()
plt.xscale('log')
plt.yscale('log')
plt.grid(True, which="both", ls="--", linewidth=0.25)
plt.axhline(y=1, color='gray', linestyle='--')
plt.axvline(x=1, color='gray', linestyle='--')
plt.xticks(fontsize=14)
plt.yticks(fontsize=14)

used_systems = []
# Plot with error bars (xerr and yerr supply x and y CI)

for i in range(len(x)):
    alpha = 0.75
    system = all_systems[i]
    print(i,x[i],x_ci[i],y[i],y_ci[i],system,colors[i])
    if (min(x_ci[i]) < 1. and max(x_ci[i]) > 1.) and \
       (min(y_ci[i]) < 1. and max(y_ci[i]) > 1.):
        alpha = 0.05
    elif (min(x_ci[i]) < 1. and max(x_ci[i]) > 1.) or \
         (min(y_ci[i]) < 1. and max(y_ci[i]) > 1.):
        alpha = 0.25 
    if system not in used_systems and (x[i] < 10. and y[i] < 10.):
        ax.errorbar(x[i], y[i], xerr=x_err[i], yerr=y_err[i], fmt='o', c=colors[i], alpha = alpha, markersize=3,  capsize=2, label=system)
        used_systems.append(system)
    elif system in used_systems and (x[i] < 10. and y[i] < 10.):   
        ax.errorbar(x[i], y[i], xerr=x_err[i], yerr=y_err[i], fmt='o', c=colors[i], alpha = alpha, markersize=3,  capsize=2)
ax.set_xlabel('Father OR')
ax.set_ylabel('Mother OR')
ax.set_title(x_term + ' vs ' + y_term)
ax.relim()           # Recalculate limits from all artists
ax.autoscale_view()  # Rescale the view
ax.legend()
plt.show()
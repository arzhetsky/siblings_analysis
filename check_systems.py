import pandas as pd
import numpy as np
import os


df = pd.read_csv('dis2system.csv',dtype={'type':str,'disease':str})

systems = {}
for i in range(len(df["disease"])):
    disease = df["disease"][i]
    system = df["type"][i]
    systems[system] = systems.get(system,0) + 1
    
print(systems)
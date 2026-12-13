import pandas as pd, numpy as np
df=pd.read_pickle('xau_m1_ny.pkl')
# 1) Rentabilidad media por hora del día (NY), en $ y por año-bloque
h=df.c.resample('1h').last().dropna()
r=h.diff()
r=r[r.abs()<100]
g=pd.DataFrame({'r':r,'h':r.index.hour,'y':r.index.year})
t=g.groupby('h').r.agg(['mean','count'])
t['IS']=g[g.y<=2021].groupby('h').r.mean(); t['OOS']=g[g.y>=2022].groupby('h').r.mean()
print(t.round(3).to_string())

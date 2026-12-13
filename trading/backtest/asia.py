import pandas as pd, numpy as np
df=pd.read_pickle('xau_m1_ny.pkl')
m=df.index.hour*60+df.index.minute
def px(hm):
    s=df.o[m==hm]; s.index=s.index.normalize(); return s
daily=df.c.resample('1D').last().dropna(); daily.index=daily.index.normalize()
sma50=daily.rolling(50).mean().shift(1); sma200=daily.rolling(200).mean().shift(1)
cost=0.35
for a,b in [(1140,1260),(1140,1320),(1110,1260),(1140,1380),(1200,1260)]:
    e=px(a); x=px(b); j=pd.concat([e,x],axis=1,keys=['e','x']).dropna()
    j['pnl']=j.x-j.e-cost; j['pct']=j.pnl/j.e*100
    j['up50']=(daily.reindex(j.index,method='ffill')>sma50.reindex(j.index)).values
    y=j.groupby(j.index.year).pct.sum().round(1)
    a_=j[j.index.year<=2021]; b_=j[j.index.year>=2022]
    print(f"{a//60}:{a%60:02d}->{b//60}:{b%60:02d} n={len(j)} win={(j.pnl>0).mean():.2f} %/año medio={y.mean():.1f} IS_avg$={a_.pnl.mean():.3f} OOS_avg$={b_.pnl.mean():.3f} años+={int((y>0).sum())}/{len(y)}")
    print('   ',y.to_dict())
    k=j[j.up50]; print('    con filtro SMA50: %/año', k.groupby(k.index.year).pct.sum().round(1).to_dict())
bh=daily.groupby(daily.index.year).agg(['first','last']); print('buy&hold %:',((bh['last']/bh['first']-1)*100).round(1).to_dict())

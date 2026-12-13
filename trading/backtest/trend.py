import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
df=pd.read_pickle('xau_m1_ny.pkl')
x=df.copy(); x.index=x.index+pd.Timedelta(hours=7)   # día de trading 17:00->17:00 NY
D=x.resample('1D').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
D=D[D.index.dayofweek<5]
ret=D.c.pct_change().fillna(0)
cost_pct=0.35/D.c   # por cambio de posición
def ev(pos,name):
    pos=pos.shift(1).fillna(0)                 # se decide al cierre, se aplica al día siguiente
    r=pos*ret - pos.diff().abs().fillna(0)*cost_pct
    eq=(1+r).cumprod(); yrs=len(r)/252
    cagr=eq.iloc[-1]**(1/yrs)-1; vol=r.std()*np.sqrt(252); dd=(eq/eq.cummax()-1).min()
    ri=r[r.index.year<=2021]; ro=r[r.index.year>=2022]
    sh=lambda s: s.mean()/s.std()*np.sqrt(252) if s.std()>0 else 0
    yr=(r.groupby(r.index.year).apply(lambda s:(1+s).prod()-1)*100).round(1)
    print(f"{name:38s} CAGR={cagr*100:5.1f}% Sharpe={sh(r):.2f} IS={sh(ri):.2f} OOS={sh(ro):.2f} maxDD={dd*100:5.1f}% en_mercado={(pos!=0).mean()*100:.0f}% cambios={int(pos.diff().abs().sum())} años+={(yr>0).sum()}/{len(yr)}")
    return yr
c=D.c
ev(pd.Series(1,index=D.index),'Comprar y mantener')
for n in [50,100,200]:
    s=c.rolling(n).mean()
    ev((c>s).astype(float),f'Largo si precio>SMA{n}')
    ev(np.where(c>s,1,-1)*1.0+0*c,f'Largo/corto SMA{n}')
for f,sl in [(20,50),(50,200)]:
    a=c.rolling(f).mean(); b=c.rolling(sl).mean()
    ev((a>b).astype(float),f'Cruce SMA{f}/{sl} solo largo')
for n in [20,55]:
    up=D.h.rolling(n).max().shift(1); dn=D.l.rolling(n//2).min().shift(1)
    p=pd.Series(np.nan,index=D.index); p[c>up]=1; p[c<dn]=0; p=p.ffill().fillna(0)
    ev(p,f'Donchian {n}/{n//2} solo largo')
# momentum 12 meses (TSMOM)
for L in [60,126,252]:
    ev((c.pct_change(L)>0).astype(float),f'Momentum {L}d solo largo')
# RSI2 mean reversion (Connors) con SMA200
d=c.diff(); up=d.clip(lower=0).ewm(alpha=1/2).mean(); dw=(-d.clip(upper=0)).ewm(alpha=1/2).mean(); rsi=100-100/(1+up/dw)
p=pd.Series(np.nan,index=D.index); p[(rsi<10)&(c>c.rolling(200).mean())]=1; p[rsi>70]=0; p=p.ffill().fillna(0)
ev(p,'RSI2<10 compra (sobre SMA200)')
D.to_pickle('daily.pkl')

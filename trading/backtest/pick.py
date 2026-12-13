import pandas as pd, numpy as np
D=pd.read_pickle('daily.pkl'); c=D.c; ret=c.pct_change().fillna(0); cost=0.35/c
def series(pos):
    pos=pos.shift(1).fillna(0); r=pos*ret-pos.diff().abs().fillna(0)*cost; return r,pos
out={}
out['Comprar y mantener']=series(pd.Series(1.0,index=c.index))[0]
for L in [90,105,126,150,180]:
    r,p=series((c.pct_change(L)>0).astype(float)); out[f'Mom{L}']=r
yr=pd.DataFrame({k:v.groupby(v.index.year).apply(lambda s:(1+s).prod()-1)*100 for k,v in out.items()}).round(1)
print(yr.to_string())
for k,v in out.items():
    eq=(1+v).cumprod(); print(k, 'final x',round(eq.iloc[-1],2),'DD',round(((eq/eq.cummax())-1).min()*100,1),'Sharpe',round(v.mean()/v.std()*np.sqrt(252),2))
r,p=series((c.pct_change(126)>0).astype(float))
ch=p.diff().fillna(0); entries=ch[ch>0].index; exits=ch[ch<0].index
tr=[]
for e in entries:
    x=exits[exits>e]; x=x[0] if len(x) else c.index[-1]
    tr.append((c.shift(1)[e], c.shift(1)[x]))
tr=pd.DataFrame(tr,columns=['e','x']); tr['pnl%']=(tr.x/tr.e-1)*100
print('operaciones',len(tr),'acierto',round((tr['pnl%']>0).mean()*100,1),'ganancia media %',round(tr['pnl%'][tr['pnl%']>0].mean(),1),'pérdida media %',round(tr['pnl%'][tr['pnl%']<0].mean(),1))

import pandas as pd, numpy as np, itertools, sys, os
from multiprocessing import Pool
INST=os.environ.get('INST','nq')
df=pd.read_pickle(f'{INST}_m1_ny.pkl')
COST={'nq':1.0,'xau':0.35}[INST]
m=df.index.hour*60+df.index.minute
rth=df[(m>=570)&(m<960)]
mins=(rth.index.hour*60+rth.index.minute).values
O,H,L,C=[rth[k].values for k in 'ohlc']
g=pd.Series(np.arange(len(rth))).groupby(rth.index.date).agg(['min','max'])
DAYS=list(zip(g.index,g['min'].values,g['max'].values))
def run(lvl='or',tgt='opp',end=720,rr=2.0,buf=0.0,side='both',cost=COST,minsweep=0.0):
    out=[]; prevH=prevL=None
    for d,a,b in DAYS:
        mm=mins[a:b+1]
        pre=(mm>=570)&(mm<600)
        if pre.sum()<20 or not (mm==600).any():
            prevH,prevL=H[a:b+1].max(),L[a:b+1].min(); continue
        orH,orL=H[a:b+1][pre].max(),L[a:b+1][pre].min()
        if lvl=='or': LH,LL=orH,orL
        elif lvl=='pd':
            if prevH is None: prevH,prevL=H[a:b+1].max(),L[a:b+1].min(); continue
            LH,LL=prevH,prevL
        else:  # el más cercano de los dos
            if prevH is None: prevH,prevL=H[a:b+1].max(),L[a:b+1].min(); continue
            LH,LL=orH,orL
        i10=a+int(np.argmax(mm==600)); o10=O[i10]
        sweptH=sweptL=False; exH=-1e18; exL=1e18; trade=None
        for i in range(i10,b+1):
            if mins[i]>=end: break
            if H[i]>LH+minsweep: sweptH=True
            if L[i]<LL-minsweep: sweptL=True
            if sweptH: exH=max(exH,H[i])
            if sweptL: exL=min(exL,L[i])
            if sweptH and side in('both','short') and C[i]<LH and C[i]<O[i]:
                sl=exH+buf; e=C[i]; r=sl-e
                tp={'opp':LL,'o10':o10,'rr':e-rr*r}[tgt]
                if r>0 and tp<e: trade=(-1,i,e,sl,tp,r); break
            if sweptL and side in('both','long') and C[i]>LL and C[i]>O[i]:
                sl=exL-buf; e=C[i]; r=e-sl
                tp={'opp':LH,'o10':o10,'rr':e+rr*r}[tgt]
                if r>0 and tp>e: trade=(1,i,e,sl,tp,r); break
        prevH,prevL=H[a:b+1].max(),L[a:b+1].min()
        if not trade: continue
        dd,i,e,sl,tp,r=trade; res=None
        for k in range(i+1,b+1):
            if (L[k]<=sl if dd==1 else H[k]>=sl): res=(sl-e)*dd; break
            if (H[k]>=tp if dd==1 else L[k]<=tp): res=(tp-e)*dd; break
        if res is None: res=(C[b]-e)*dd
        out.append((pd.Timestamp(d).year,dd,(res-cost)/r,r))
    return pd.DataFrame(out,columns=['y','d','R','risk'])
def summ(t):
    a=t[t.y<=2021].R; b=t[t.y>=2022].R
    return dict(n=len(t),win=round((t.R>0).mean()*100,1),avgR=round(t.R.mean(),3),IS=round(a.mean(),3),OOS=round(b.mean(),3),totR=round(t.R.sum(),1),yrs_pos=int((t.groupby('y').R.sum()>0).sum()))
G=list(itertools.product(['or','pd'],['opp','o10','rr'],[660,720,780],[1.0,1.5,2.0,3.0],['both','long','short']))
def f(gg):
    lvl,tgt,end,rr,side=gg
    if tgt!='rr' and rr!=2.0: return None
    t=run(lvl=lvl,tgt=tgt,end=end,rr=rr,side=side)
    if len(t)<80: return None
    d=dict(inst=INST,niveles=lvl,objetivo=tgt if tgt!='rr' else f'{rr}R',hasta=f'{end//60}:{end%60:02d}',lado=side,riesgo_med=round(t.risk.median(),1)); d.update(summ(t)); return d
if __name__=='__main__':
    with Pool(4) as p: R=[x for x in p.map(f,G) if x]
    D=pd.DataFrame(R); pd.set_option('display.width',250); D.to_csv(f'tenam_{INST}.csv',index=False)
    print(INST,len(D),'configs | avgR>0:',(D.avgR>0).sum(),'| ambas mitades>0:',((D.IS>0)&(D.OOS>0)).sum(),'| mediana',D.avgR.median())
    print(D.sort_values('avgR',ascending=False).head(12).to_string(index=False))
    b=D[(D.niveles=='or')&(D.objetivo=='opp')&(D.hasta=='12:00')&(D.lado=='both')]; print('versión del video:'); print(b.to_string(index=False))

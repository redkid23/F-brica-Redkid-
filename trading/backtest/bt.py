import pandas as pd, numpy as np, itertools, sys
df=pd.read_pickle('xau_m1_ny.pkl')
df=df[(df.index.hour*60+df.index.minute>=570)&(df.index.hour*60+df.index.minute<960)]
mins=(df.index.hour*60+df.index.minute).values
days={}
dkey=df.index.date
O,H,L,C=[df[k].values for k in 'ohlc']
idx=pd.Series(np.arange(len(df))).groupby(dkey).agg(['min','max'])
DAYS=[(d,a,b) for d,(a,b) in zip(idx.index,idx.values)]

def run(rr=2.0, sl='opp', rng=5, tf=1, entry_end=720, close_at=955, cost=0.35, side='both', maxr=0, minr=0, fade=0, filt='none', retest=0):
    prev=None
    out=[]
    for d,a,b in DAYS:
        m=mins[a:b+1]
        if m[0]!=570: continue  # sin vela 9:30
        r=(m>=570)&(m<570+rng)
        if r.sum()<rng-1: continue
        hi=H[a:b+1][r].max(); lo=L[a:b+1][r].min(); R=hi-lo
        rc=C[a:b+1][r][-1]-O[a]
        pd_dir=prev; prev=np.sign(C[b]-O[a])
        if R<=0 or (maxr and R>maxr) or (minr and R<minr): continue
        sig=None
        for j in range(a,b+1):
            mm=mins[j]
            if mm<570+rng: continue
            if mm>=entry_end: break
            if tf==5 and (mm+1)%5!=0: continue   # cierre de vela de 5 min
            c=C[j]
            if c>hi and side in('both','long'): sig=(j,1,c); break
            if c<lo and side in('both','short'): sig=(j,-1,c); break
        if not sig: continue
        j,dirn,c=sig
        if filt=='candle' and np.sign(rc)!=dirn: continue
        if filt=='prevday' and (pd_dir is None or pd_dir!=dirn): continue
        if filt=='antiprev' and (pd_dir is None or pd_dir==dirn): continue
        if fade:
            dirn=-dirn
        if j+1>b: continue
        stop = ((lo if dirn==1 else hi) if sl=='opp' else (hi+lo)/2) if not fade else (c - dirn*R)
        dist=(c-stop)*dirn
        if dist<=0: continue
        tp=c+dirn*rr*dist
        e=O[j+1]
        if retest:
            lvl = hi if dirn==1 else lo
            jj=None
            for k in range(j+1,b+1):
                if mins[k]>=entry_end+60: break
                if (L[k]<=lvl if dirn==1 else H[k]>=lvl): jj=k; break
            if jj is None: continue
            e=min(lvl,O[jj]) if dirn==1 else max(lvl,O[jj]); j=jj-1
            dist=(e-stop)*dirn; tp=e+dirn*rr*dist
        if (e-stop)*dirn<=0: out.append((d,dirn,(stop-e)*dirn - cost,dist,'gap')); continue
        res=None
        for k in range(j+1,b+1):
            if mins[k]>=close_at: res=((O[k]-e)*dirn,'time'); break
            hs = (L[k]<=stop) if dirn==1 else (H[k]>=stop)
            ht = (H[k]>=tp) if dirn==1 else (L[k]<=tp)
            if hs: res=((stop-e)*dirn,'sl'); break
            if ht: res=((tp-e)*dirn,'tp'); break
        if res is None: res=((C[b]-e)*dirn,'time')
        out.append((d,dirn,res[0]-cost,dist,res[1]))
    t=pd.DataFrame(out,columns=['d','dir','pnl','risk','how'])
    t['R']=t.pnl/t.risk
    t['y']=pd.to_datetime(t.d).dt.year
    return t

def stats(t, label=''):
    eq=(1+0.01*t.R).cumprod()
    dd=(eq/eq.cummax()-1).min()
    gw=t.R[t.R>0].sum(); gl=-t.R[t.R<0].sum()
    return dict(cfg=label,n=len(t),win=round((t.R>0).mean()*100,1),avgR=round(t.R.mean(),3),
                PF=round(gw/gl,2) if gl else 99,totR=round(t.R.sum(),1),
                cagr_eq=round(eq.iloc[-1],2),maxDD=round(dd*100,1))

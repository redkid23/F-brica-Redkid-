# Fibonacci "experto": estructura LH/LL + ruptura de estructura + zona (golden pocket / OTE)
# + vela de confirmación (estrella fugaz/martillo, envolvente, rechazo) + filtro RSI opcional
import pandas as pd, numpy as np, itertools
from multiprocessing import Pool
df=pd.read_pickle('xau_m1_ny.pkl')
import os; TF=os.environ.get('TF','5min')
def bars(tf):
    B=df.resample(tf).agg({'o':'first','h':'max','l':'min','c':'last'}).dropna(); return B
B=bars(TF)
O,H,L,C=[B[k].values for k in 'ohlc']; T=B.index; Y=T.year.values; MIN=(T.hour*60+T.minute).values; n=len(B)
d=B.c.diff(); up=d.clip(lower=0).ewm(alpha=1/14).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/14).mean()
RSI=(100-100/(1+up/dn)).values; RSIMA=pd.Series(RSI).rolling(14).mean().values
EMA=B.c.ewm(span=200,adjust=False).mean().values
body=np.abs(C-O); rng=H-L+1e-9; uw=H-np.maximum(C,O); lw=np.minimum(C,O)-L
STAR=(uw>=2*body)&(uw>=0.5*rng)          # estrella fugaz (bajista)
HAMM=(lw>=2*body)&(lw>=0.5*rng)          # martillo (alcista)
ENGd=(C<O)&(np.roll(C,1)>np.roll(O,1))&(C<=np.roll(O,1))&(O>=np.roll(C,1))
ENGu=(C>O)&(np.roll(C,1)<np.roll(O,1))&(C>=np.roll(O,1))&(O<=np.roll(C,1))
PV={}
def pivots(N):
    hm=pd.Series(H).rolling(2*N+1,center=True).max().values; lm=pd.Series(L).rolling(2*N+1,center=True).min().values
    ph=np.zeros(n,bool); pl=np.zeros(n,bool); ph[N:]=(H==hm)[:-N]; pl[N:]=(L==lm)[:-N]; return ph,pl
def run(N=10,minleg=0.25,z1=0.618,z2=0.786,slf=1.0,slbuf=0.0,tpf=0.0,conf='star',struct=1,bos=1,rsi=0,sess=0,expire=60,cost=0.35):
    if N not in PV: PV[N]=pivots(N)
    ph,pl=PV[N]
    hs=[];ls=[]   # historial de pivotes (precio, índice)
    setup=None; pos=None; out=[]
    for i in range(2*N+2,n):
        if pos:
            dd,e,sl,tp,risk,yr=pos
            if (H[i]>=sl if dd==-1 else L[i]<=sl): out.append((yr,dd,((sl-e)*dd-cost)/risk)); pos=None
            elif (L[i]<=tp if dd==-1 else H[i]>=tp): out.append((yr,dd,((tp-e)*dd-cost)/risk)); pos=None
        j=i-N
        if ph[i]: hs.append((H[j],j))
        if pl[i]: ls.append((L[j],j))
        new=None
        if pl[i] and hs and len(ls)>=2 and hs[-1][1]<ls[-1][1]:
            Hh,Lh=hs[-1][0],ls[-1][0]
            ok = Hh-Lh>=C[i]*minleg/100
            if struct: ok = ok and len(hs)>=2 and hs[-1][0]<hs[-2][0]      # máximo más bajo (LH)
            if bos: ok = ok and Lh<ls[-2][0]                                  # rompe el mínimo anterior (LL / BOS)
            if ok: new=(-1,Hh,Lh,i)
        if ph[i] and ls and len(hs)>=2 and ls[-1][1]<hs[-1][1]:
            Ll,Hl=ls[-1][0],hs[-1][0]
            ok = Hl-Ll>=C[i]*minleg/100
            if struct: ok = ok and len(ls)>=2 and ls[-1][0]>ls[-2][0]      # mínimo más alto (HL)
            if bos: ok = ok and Hl>hs[-2][0]
            if ok: new=(1,Ll,Hl,i)
        if new and not pos: setup=new
        if pos or setup is None or setup[3]==i: continue
        dd,A,Z,t0=setup
        lo_=Z+(A-Z)*z1; hi_=Z+(A-Z)*z2       # zona entre z1 y z2
        sl=Z+(A-Z)*slf + (A-Z)*slbuf; tp=Z+(A-Z)*tpf
        if i-t0>expire or (L[i]<Z if dd==-1 else H[i]>Z) or (H[i]>=sl if dd==-1 else L[i]<=sl): setup=None; continue
        if sess and not (180<=MIN[i]<720): continue
        inzone = (H[i]>=lo_) if dd==-1 else (L[i]<=lo_)
        if not inzone: continue
        if conf=='limit':
            e=max(lo_,O[i]) if dd==-1 else min(lo_,O[i])
        else:
            if dd==-1:
                pat={'star':STAR[i]&(C[i]<O[i]+1e9),'engulf':ENGd[i],'rej':(C[i]<lo_)&(C[i]<O[i]),'any':STAR[i]|ENGd[i]}[conf]
                ok=pat and C[i]<lo_+ (hi_-lo_)  # cierre dentro o debajo de la zona
            else:
                pat={'star':HAMM[i],'engulf':ENGu[i],'rej':(C[i]>lo_)&(C[i]>O[i]),'any':HAMM[i]|ENGu[i]}[conf]
                ok=pat and C[i]>lo_-(lo_-hi_)
            if not ok: continue
            if rsi and not ((RSI[i]<RSIMA[i]) if dd==-1 else (RSI[i]>RSIMA[i])): continue
            e=C[i]
        risk=(sl-e)*(-dd)
        if risk<=0.2: setup=None; continue
        if conf=='limit' and (H[i]>=sl if dd==-1 else L[i]<=sl): out.append((Y[i],dd,(-risk-cost)/risk)); setup=None; continue
        pos=(dd,e,sl,tp,risk,Y[i]); setup=None
    return pd.DataFrame(out,columns=['y','d','R'])
def summ(t):
    a=t[t.y<=2021].R; b=t[t.y>=2022].R
    return dict(n=len(t),win=round((t.R>0).mean()*100,1),avgR=round(t.R.mean(),3),IS=round(a.mean(),3),OOS=round(b.mean(),3),
                totR=round(t.R.sum(),1),yrs_pos=int((t.groupby('y').R.sum()>0).sum()))
G=list(itertools.product([3,5,10],[0.5,1.0],[(0.618,0.65),(0.618,0.786)],[(1.0,0.0),(0.786,0.1)],[0.0,-0.272],['star','engulf','rej','any','limit'],[0,1],[0,1]))
def f(g):
    N,ml,(z1,z2),(slf,buf),tpf,conf,rsi,sess=g
    if conf=='limit' and rsi: return None
    t=run(N=N,minleg=ml,z1=z1,z2=z2,slf=slf,slbuf=buf,tpf=tpf,conf=conf,rsi=rsi,sess=sess)
    if len(t)<100: return None
    dct=dict(N=N,leg=ml,zona=f"{z1}-{z2}",sl=f"{slf}+{buf}",tp=tpf,conf=conf,rsi=rsi,sess=sess); dct.update(summ(t)); return dct
if __name__=='__main__':
    with Pool(4) as p: r=[x for x in p.map(f,G) if x]
    D=pd.DataFrame(r); D.to_csv('fib2grid.csv',index=False); pd.set_option('display.width',250)
    print(len(D),'configs | IS>0 y OOS>0:',((D.IS>0)&(D.OOS>0)).sum(),'| mediana avgR',D.avgR.median())
    print(D.sort_values('avgR',ascending=False).head(15).to_string())
    print(D[(D.IS>0)&(D.OOS>0)].sort_values('n',ascending=False).head(15).to_string())

import pandas as pd, numpy as np, itertools
from multiprocessing import Pool
df=pd.read_pickle('xau_m1_ny.pkl')
B=df.resample('5min').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
O,H,L,C=[B[k].values for k in 'ohlc']; T=B.index; Y=T.year.values
MIN=(T.hour*60+T.minute).values
ema=B.c.ewm(span=200,adjust=False).mean().values
n=len(B)
def pivots(N):
    hm=pd.Series(H).rolling(2*N+1,center=True).max().values
    lm=pd.Series(L).rolling(2*N+1,center=True).min().values
    ph=np.zeros(n,bool); pl=np.zeros(n,bool)
    ph[N:]=(H==hm)[:-N] if N else H==hm   # confirmada en i = j+N
    pl[N:]=(L==lm)[:-N]
    return ph,pl
PV={}
def run(N=10,minleg=5,ent=0.618,slf=0.886,tpf=0.0,mode='limit',trend=0,sess=0,expire=48,cost=0.35):
    if N not in PV: PV[N]=pivots(N)
    ph,pl=PV[N]
    lastH=lastHi=lastL=lastLi=None
    setup=None; pos=None; out=[]
    for i in range(2*N+1,n):
        # gestionar posición
        if pos:
            d,e,sl,tp,risk,yr=pos
            hitsl = H[i]>=sl if d==-1 else L[i]<=sl
            hittp = L[i]<=tp if d==-1 else H[i]>=tp
            if hitsl: out.append((yr,d,((sl-e)*d-cost)/risk)); pos=None
            elif hittp: out.append((yr,d,((tp-e)*d-cost)/risk)); pos=None
        # nuevos pivotes
        j=i-N
        if ph[i]: lastH,lastHi=H[j],j
        if pl[i]: lastL,lastLi=L[j],j
        newset=None
        if pl[i] and lastHi is not None and lastHi<lastLi and lastH-lastL>=minleg*(C[i]/100 if minleg<3 else 1):
            newset=(-1,lastH,lastL,i)   # tramo bajista -> vender retroceso
        if ph[i] and lastLi is not None and lastLi<lastHi and lastH-lastL>=minleg*(C[i]/100 if minleg<3 else 1):
            newset=(1,lastL,lastH,i)    # tramo alcista -> comprar retroceso
        if newset:
            d=newset[0]
            if trend and ((d==-1 and C[i]>ema[i]) or (d==1 and C[i]<ema[i])): newset=None
        if newset: setup=newset
        if pos or setup is None or (setup and setup[3]==i): continue
        d,a,b,t0=setup   # a = inicio (1.0), b = fin (0)
        leg=abs(a-b)
        lvl=b + d*(-1)*0 + (a-b)*ent      # nivel de entrada
        sl=b+(a-b)*slf; tp=b+(a-b)*tpf
        if i-t0>expire or (L[i]<b if d==-1 else H[i]>b): setup=None; continue
        if sess and not (180<=MIN[i]<720): continue
        if mode=='limit':
            touched = H[i]>=lvl if d==-1 else L[i]<=lvl
            if touched:
                e = max(lvl,O[i]) if d==-1 else min(lvl,O[i])
                if (sl-e)*(-d)<=0: setup=None; continue
                risk=abs(sl-e)
                if (H[i]>=sl if d==-1 else L[i]<=sl): out.append((Y[i],d,(-risk-cost)/risk))
                else: pos=(d,e,sl,tp,risk,Y[i])
                setup=None
        else:  # confirmación: la vela toca el nivel y cierra de vuelta (rechazo)
            touched = H[i]>=lvl if d==-1 else L[i]<=lvl
            rej = (C[i]<lvl and C[i]<O[i]) if d==-1 else (C[i]>lvl and C[i]>O[i])
            if touched and rej and (H[i]<sl if d==-1 else L[i]>sl):
                e=C[i]; risk=abs(sl-e)
                if risk>0: pos=(d,e,sl,tp,risk,Y[i])
                setup=None
    return pd.DataFrame(out,columns=['y','d','R'])
def summ(t):
    a=t[t.y<=2021].R; b=t[t.y>=2022].R
    return dict(n=len(t),win=round((t.R>0).mean()*100,1),avgR=round(t.R.mean(),3),IS=round(a.mean(),3),OOS=round(b.mean(),3),
                totR=round(t.R.sum(),1),yrs_pos=int((t.groupby('y').R.sum()>0).sum()))

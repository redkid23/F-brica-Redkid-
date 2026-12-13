import pandas as pd, numpy as np, itertools
from multiprocessing import Pool
df=pd.read_pickle('xau_m1_ny.pkl')
B=df.resample('5min').agg({'o':'first','h':'max','l':'min','c':'last'}).dropna()
O,H,L,C=[B[k].values for k in 'ohlc']; T=B.index; n=len(B)
Y=T.year.values; MIN=(T.hour*60+T.minute).values; DAY=T.normalize().values
BH=np.maximum(O,C); BL=np.minimum(O,C)
d=B.c.diff(); up=d.clip(lower=0).ewm(alpha=1/14).mean(); dn=(-d.clip(upper=0)).ewm(alpha=1/14).mean()
RSI=(100-100/(1+up/dn)).values
# tendencia 4h (vela 4h ya cerrada)
H4=df.c.resample('4h').last().dropna()
tr={}
for L_ in [50,200]:
    e=H4.ewm(span=L_,adjust=False).mean()
    s=(np.sign(H4-e)).shift(1)                 # solo vela 4h cerrada
    s.index=s.index+pd.Timedelta(hours=4)      # disponible al cierre de esa vela
    tr[L_]=s.reindex(T,method='ffill').fillna(0).values
# filtro de noticias: rango de la vela 8:30 (1 min) vs su mediana de 60 días
m=df[(df.index.hour==8)&(df.index.minute==30)]
r=(m.h-m.l); r.index=r.index.normalize()
NEWS=(r>3*r.rolling(60,min_periods=20).median().shift(1))
NEWSD=set(NEWS[NEWS].index.values)
PV={}
def piv(N):
    hm=pd.Series(BH).rolling(2*N+1,center=True).max().values; lm=pd.Series(BL).rolling(2*N+1,center=True).min().values
    ph=np.zeros(n,bool); pl=np.zeros(n,bool); ph[N:]=(BH==hm)[:-N]; pl[N:]=(BL==lm)[:-N]; return ph,pl
def run(N=10,minleg=0.0,trend=50,rsi=0,win=(570,720),slf=0.886,tpf=0.0,news=1,cost=0.35,expire=60):
    if N not in PV: PV[N]=piv(N)
    ph,pl=PV[N]; TR=tr[trend] if trend else np.zeros(n)
    lH=lHi=lL=lLi=None; setup=None; pos=None; out=[]; lastday=None
    for i in range(2*N+2,n):
        if pos:
            dd,e,sl,tp,risk,yr=pos
            if (H[i]>=sl if dd==-1 else L[i]<=sl): out.append((yr,dd,((sl-e)*dd-cost)/risk)); pos=None
            elif (L[i]<=tp if dd==-1 else H[i]>=tp): out.append((yr,dd,((tp-e)*dd-cost)/risk)); pos=None
            elif MIN[i]>=955 and DAY[i]==pos[6] if len(pos)>6 else False: pass
        j=i-N
        if ph[i]: lH,lHi=BH[j],j
        if pl[i]: lL,lLi=BL[j],j
        if not pos:
            if pl[i] and lHi is not None and lHi<lLi and lH-lL>=C[i]*minleg/100: setup=(-1,lH,lL,i)
            if ph[i] and lLi is not None and lLi<lHi and lH-lL>=C[i]*minleg/100: setup=(1,lL,lH,i)
        if pos or setup is None or setup[3]==i: continue
        dd,A,Z,t0=setup
        lvl=Z+(A-Z)*0.618; sl=Z+(A-Z)*slf; tp=Z+(A-Z)*tpf
        if i-t0>expire or (L[i]<Z if dd==-1 else H[i]>Z) or (C[i]>=sl if dd==-1 else C[i]<=sl): setup=None; continue
        if not (win[0]<=MIN[i]<win[1]): continue
        if lastday==DAY[i]: continue
        if news and DAY[i] in NEWSD: continue
        if trend and TR[i]!=dd: continue
        touch = H[i]>=lvl if dd==-1 else L[i]<=lvl
        conf = (C[i]<lvl and C[i]<O[i]) if dd==-1 else (C[i]>lvl and C[i]>O[i])
        if not (touch and conf): continue
        if rsi and not ((RSI[i-1]>=rsi or RSI[i]>=rsi) if dd==-1 else (RSI[i-1]<=100-rsi or RSI[i]<=100-rsi)): continue
        e=C[i]; risk=(sl-e)*(-dd)
        if risk<=0.2: continue
        pos=(dd,e,sl,tp,risk,Y[i]); setup=None; lastday=DAY[i]
    return pd.DataFrame(out,columns=['y','d','R'])
def summ(t):
    a=t[t.y<=2021].R; b=t[t.y>=2022].R
    return dict(n=len(t),win=round((t.R>0).mean()*100,1),avgR=round(t.R.mean(),3),IS=round(a.mean(),3),OOS=round(b.mean(),3),
                totR=round(t.R.sum(),1),yrs_pos=int((t.groupby('y').R.sum()>0).sum()))
G=list(itertools.product([5,10],[0.0,0.5,1.0],[0,50,200],[0,55,60,70],[(480,720),(570,720),(570,960)],[0.836,0.886,1.0],[1]))
def f(g):
    N,ml,trn,rs,w,slf,nw=g
    t=run(N=N,minleg=ml,trend=trn,rsi=rs,win=w,slf=slf,news=nw)
    if len(t)<60: return None
    dct=dict(N=N,tramo=ml,tend4h=trn,rsi=rs,horario=f"{w[0]//60}:{w[0]%60:02d}-{w[1]//60}:{w[1]%60:02d}",sl=slf); dct.update(summ(t)); return dct
if __name__=='__main__':
    print('días de noticias detectados:',len(NEWSD))
    with Pool(4) as p: R=[x for x in p.map(f,G) if x]
    D=pd.DataFrame(R); D.to_csv('mine.csv',index=False); pd.set_option('display.width',250)
    print(len(D),'configs | avgR>0:',(D.avgR>0).sum(),'| ambas mitades>0:',((D.IS>0)&(D.OOS>0)).sum(),'| mediana',D.avgR.median())
    print(D.sort_values('avgR',ascending=False).head(15).to_string(index=False))
    print(D.groupby('tend4h').avgR.median().round(3).to_dict(), D.groupby('rsi').avgR.median().round(3).to_dict(), D.groupby('tramo').avgR.median().round(3).to_dict(), D.groupby('sl').avgR.median().round(3).to_dict(), D.groupby('horario').avgR.median().round(3).to_dict())

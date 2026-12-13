from bt import *
from multiprocessing import Pool
import itertools
G=list(itertools.product([1.0,1.5,2.0,3.0,99],['opp','mid'],[1,5],[600,720],[0,4],['none','candle','prevday','antiprev'],[0,1]))
def f(g):
    rr,sl,tf,ee,mr,fl,rt=g
    t=run(rr=rr,sl=sl,tf=tf,entry_end=ee,minr=mr,filt=fl,retest=rt)
    if len(t)<200: return None
    a=t[t.y<=2021]; b=t[t.y>=2022]
    return dict(rr=rr,sl=sl,tf=tf,ee=ee,minr=mr,filt=fl,ret=rt,n=len(t),
      IS=round(a.R.mean(),3),IS_PF=stats(a)['PF'],OOS=round(b.R.mean(),3),OOS_PF=stats(b)['PF'],
      win=round((t.R>0).mean()*100,1),totR=round(t.R.sum(),1),yrs_pos=int((t.groupby('y').R.sum()>0).sum()))
if __name__=='__main__':
    with Pool(4) as p: res=[r for r in p.map(f,G) if r]
    d=pd.DataFrame(res); d.to_csv('grid2.csv',index=False)
    pd.set_option('display.width',250)
    print(len(d),'configs; con IS>0 y OOS>0:',((d.IS>0)&(d.OOS>0)).sum())
    print(d.sort_values('IS',ascending=False).head(15).to_string())
    print(d[(d.IS>0)&(d.OOS>0)].sort_values('OOS',ascending=False).head(15).to_string())

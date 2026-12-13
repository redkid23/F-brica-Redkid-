from fib import *
G=list(itertools.product([5,10,20],[0.25,0.5,1.0],[0.836,0.886,1.0],[0.0,0.382],['limit','confirm'],[0,1],[0,1]))
def f(g):
    N,ml,slf,tpf,mode,tr,ss=g
    t=run(N=N,minleg=ml,slf=slf,tpf=tpf,mode=mode,trend=tr,sess=ss)
    if len(t)<150: return None
    d=dict(N=N,leg_pct=ml,sl=slf,tp=tpf,mode=mode,trend=tr,sess=ss); d.update(summ(t)); return d
if __name__=='__main__':
    with Pool(4) as p: r=[x for x in p.map(f,G) if x]
    d=pd.DataFrame(r); d.to_csv('fibgrid2.csv',index=False); pd.set_option('display.width',250)
    print(len(d),'configs, IS>0 y OOS>0:',((d.IS>0)&(d.OOS>0)).sum(), ' mediana avgR:',d.avgR.median())
    print(d.sort_values('avgR',ascending=False).head(12).to_string())
    print(d[(d.IS>0)&(d.OOS>0)].sort_values('OOS',ascending=False).head(10).to_string())

import os,sys; sys.path.insert(0,'.')
import itertools, pandas as pd
src=open('fib2.py').read().split("G=list(")[0]
exec(src)
rows=[]
for N,ml,(slf,buf),tpf in itertools.product([2,3,4,5,7],[0.3,0.5,0.75,1.0],[(1.0,0.0),(0.786,0.1)],[0.0,-0.272,-0.618]):
    t=run(N=N,minleg=ml,slf=slf,slbuf=buf,tpf=tpf,conf='limit')
    d=dict(TF=TF,N=N,leg=ml,sl=f"{slf}+{buf}",tp=tpf); d.update(summ(t)); rows.append(d)
D=pd.DataFrame(rows); pd.set_option('display.width',250)
print(TF,'configs',len(D),'avgR>0:',(D.avgR>0).sum(),'ambas mitades>0:',((D.IS>0)&(D.OOS>0)).sum(),'mediana',D.avgR.median())
print(D[(D.sl=='1.0+0.0')].pivot_table(index=['N','leg'],columns='tp',values='avgR').round(3).to_string())
if TF=='1h':
    t=run(N=3,minleg=0.5,slf=1.0,tpf=-0.272,conf='limit'); print(summ(t))
    print(t.groupby('y').R.agg(['count','sum',lambda x:(x>0).mean()]).round(2).to_string())
    for c in [0.5,0.8]: print('costo',c,summ(run(N=3,minleg=0.5,slf=1.0,tpf=-0.272,conf='limit',cost=c)))

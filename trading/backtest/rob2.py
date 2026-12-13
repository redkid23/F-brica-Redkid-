import sys,itertools; sys.path.insert(0,'.'); exec(open('fib4.py').read())
rows=[]
for N,ml,(slf,buf),tpf in itertools.product([2,3,4,5],[0.3,0.5,1.0],[(1.0,0.0),(0.786,0.1)],[0.0,-0.272,-0.618]):
    t=run(N=N,minleg=ml,slf=slf,slbuf=buf,tpf=tpf,conf='limit'); d=dict(N=N,leg=ml,sl=slf,tp=tpf); d.update(summ(t)); rows.append(d)
D=pd.DataFrame(rows); print(TF,'limit: positivas',(D.avgR>0).sum(),'/',len(D),'ambas mitades',((D.IS>0)&(D.OOS>0)).sum(),'mediana',D.avgR.median())
print(D.sort_values('avgR',ascending=False).head(6).to_string())
t=run(N=3,minleg=0.5,slf=1.0,tpf=-0.272,conf='limit'); print('config anterior:',summ(t))

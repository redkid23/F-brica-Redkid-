import sys,itertools; sys.path.insert(0,'.'); exec(open('fib4.py').read())
rows=[]
for conf,slf,ml,st in itertools.product(['limit','rej','star'],[0.836,0.886],[0.25,0.5,1.0],[0,1]):
    for c in [0.35,0.0]:
        t=run(N=5 if TF!='1h' else 3,minleg=ml,slf=slf,tpf=0.0,conf=conf,struct=st,bos=st,cost=c)
        if len(t)<50: continue
        d=dict(TF=TF,entrada=conf,sl=slf,tramo=ml,estructura=st,costo=c); d.update(summ(t)); rows.append(d)
D=pd.DataFrame(rows); pd.set_option('display.width',250)
print(D.sort_values('avgR',ascending=False).head(8).to_string(index=False))
print('con costo: positivas',((D.costo>0)&(D.avgR>0)).sum(),'/',(D.costo>0).sum(),'| sin costo: positivas',((D.costo==0)&(D.avgR>0)).sum(),'/',(D.costo==0).sum())

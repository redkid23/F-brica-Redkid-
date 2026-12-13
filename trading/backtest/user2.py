import sys,itertools; sys.path.insert(0,'.'); exec(open('fib4.py').read())
rows=[]
for conf,slf,ml,st in itertools.product(['limit','rej','star'],[0.836,0.886],[0.75,1.0,1.5],[0]):
    t=run(N=5,minleg=ml,slf=slf,tpf=0.0,conf=conf,struct=st,bos=st,cost=0.35)
    d=dict(entrada=conf,sl=slf,tramo=ml); d.update(summ(t)); rows.append(d)
D=pd.DataFrame(rows); pd.set_option('display.width',250); print(D.to_string(index=False))
t=run(N=5,minleg=1.0,slf=0.886,tpf=0.0,conf='limit',struct=0,bos=0); print(t.groupby('y').R.agg(['count','sum']).round(1).T.to_string())

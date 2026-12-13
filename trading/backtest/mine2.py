import sys,itertools; sys.path.insert(0,'.'); exec(open('mine.py').read().split("G=list(")[0])
rows=[]
for ml,trn,slf,nw in itertools.product([0.5,0.75,1.0,1.25],[0,50,200],[0.886,1.0],[0,1]):
    t=run(N=5,minleg=ml,trend=trn,rsi=0,win=(570,960),slf=slf,news=nw)
    d=dict(tramo=ml,tend4h=trn,sl=slf,noticias=nw); d.update(summ(t)); rows.append(d)
D=pd.DataFrame(rows); pd.set_option('display.width',250); print(D.to_string(index=False))
t=run(N=5,minleg=1.0,trend=200,rsi=0,win=(570,960),slf=0.886,news=1)
print(t.groupby('y').R.agg(['count','sum']).round(1).T.to_string())
r=t.R; print('t-stat',round(r.mean()/r.std()*np.sqrt(len(r)),2))

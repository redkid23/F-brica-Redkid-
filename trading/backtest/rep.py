from bt import *
cfgs=[('Video (1 min, SL lado opuesto, TP 2R, hasta 12:00)',dict()),
 ('Igual pero TP 1R',dict(rr=1.0)),
 ('Igual pero TP 3R',dict(rr=3.0)),
 ('Confirmando con vela de 5 min',dict(tf=5)),
 ('Stop en mitad del rango',dict(sl='mid')),
 ('Solo rangos >= $4',dict(minr=4)),
 ('Al revés (vender la ruptura falsa)',dict(fade=1)),
 ('Video SIN costos (irreal)',dict(cost=0))]
rows=[]
for n,k in cfgs:
    t=run(**k); s=stats(t,n); s['OOS22_26']=round(t[t.y>=2022].R.mean(),3); rows.append(s)
d=pd.DataFrame(rows); print(d.to_markdown(index=False))
t=run(); y=t.groupby('y').agg(ops=('R','size'),acierto=('R',lambda x:round((x>0).mean()*100,1)),R_total=('R',lambda x:round(x.sum(),1)))
print(); print(y.to_markdown())

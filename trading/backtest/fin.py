import sys; sys.path.insert(0,'.'); exec(open('fib2.py').read().split("G=list(")[0])
t=run(N=3,minleg=0.5,slf=1.0,tpf=-0.272,conf='limit')
for d,g in t.groupby('d'): print('compras' if d==1 else 'ventas',len(g),'avgR',round(g.R.mean(),3),'IS',round(g[g.y<=2021].R.mean(),3),'OOS',round(g[g.y>=2022].R.mean(),3))
for rk in [0.5,1.0]:
    eq=(1+rk/100*t.R).cumprod(); print(f'riesgo {rk}%: capital x{eq.iloc[-1]:.2f}, caída máx {((eq/eq.cummax())-1).min()*100:.1f}%')
s=(t.R<0).astype(int); m=0;c=0
for v in s: c=c+1 if v else 0; m=max(m,c)
print('peor racha de pérdidas seguidas:',m, '| ganancia media R',round(t.R[t.R>0].mean(),2),'pérdida media R',round(t.R[t.R<0].mean(),2))

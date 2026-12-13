import pandas as pd, glob
fs=sorted(glob.glob('data/*.csv'))
df=pd.concat([pd.read_csv(f,sep=';',header=None,names=['t','o','h','l','c','v']) for f in fs])
df['t']=pd.to_datetime(df['t'],format='%Y%m%d %H%M%S')+pd.Timedelta(hours=5)
df['t']=df['t'].dt.tz_localize('UTC').dt.tz_convert('America/New_York')
df=df.drop_duplicates('t').sort_values('t').set_index('t')[['o','h','l','c']]
df.to_pickle('xau_m1_ny.pkl')
print(len(df), df.index[0], df.index[-1])

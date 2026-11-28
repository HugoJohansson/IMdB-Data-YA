import pandas as pd, numpy as np, json
m=pd.read_pickle('../data/dfg.pkl')
m['pol']=(m.r1+m.r10)/m.n
mm=m[m.genres.notna()].copy()
e=mm.assign(genre=mm.genres.str.split(',')).explode('genre')
yrs=list(range(2005,2023))
tot=mm.groupby('year').size()
G=['Drama','Romance','Horror','Sci-Fi','Fantasy','Adventure']
share={g:[round(float((e[(e.genre==g)&(e.year==y)].shape[0])/tot[y]*100),1) for y in yrs] for g in G}
cnt=[int(tot[y]) for y in yrs]
t=e.groupby('genre').agg(films=('n','size'),w=('wmean','mean'),med=('n','median'),pol=('pol','mean')).reset_index()
t=t[t.films>=30].sort_values('w',ascending=False)
rank=[dict(g=r.genre,k=int(r.films),w=round(float(r.w),2),med=round(float(r.med)/1000),pol=round(float(r.pol),3)) for r in t.itertuples()]
# YA-film genres (from tooltips)
gmap={r.title+'|'+str(r.year):r.genres for r in mm.itertuples()}
json.dump(dict(yrs=yrs,share=share,cnt=cnt,rank=rank,unm=int(m.genres.isna().sum()),N=len(mm)),open('genre.json','w'),ensure_ascii=False)
print(share['Romance'][yrs.index(2010)],share['Romance'][yrs.index(2020)],cnt)
print(share['Sci-Fi']);print(share['Horror']);
for r in rank: print(r)

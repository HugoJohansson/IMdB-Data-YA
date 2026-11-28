import pandas as pd, numpy as np, json
from scipy.stats import spearmanr
df=pd.read_pickle('../data/dfg.pkl').reset_index(drop=True)
R=[f'r{i}' for i in range(1,11)]
df['pol']=(df.r1+df.r10)/df.n
def row(t,y=None):
    m=df[df.title==t]
    if y: m=m[m.year==y]
    assert len(m)==1,(t,len(m))
    return m.iloc[0]
S={
 'HP':['Harry Potter and the Sorcerer\'s Stone','Harry Potter and the Chamber of Secrets','Harry Potter and the Prisoner of Azkaban','Harry Potter and the Goblet of Fire','Harry Potter and the Order of the Phoenix','Harry Potter and the Half-Blood Prince','Harry Potter and the Deathly Hallows: Part 1','Harry Potter and the Deathly Hallows: Part 2'],
 'HG':['The Hunger Games','The Hunger Games: Catching Fire','The Hunger Games: Mockingjay - Part 1','The Hunger Games: Mockingjay - Part 2','The Hunger Games: The Ballad of Songbirds & Snakes'],
 'TW':['Twilight','The Twilight Saga: New Moon','The Twilight Saga: Eclipse','The Twilight Saga: Breaking Dawn - Part 1','The Twilight Saga: Breaking Dawn - Part 2'],
 'DV':['Divergent','The Divergent Series: Insurgent','The Divergent Series: Allegiant'],
 'MR':['The Maze Runner','Maze Runner: The Scorch Trials','Maze Runner: The Death Cure'],
}
OTH=[('Eragon',2006),('The Golden Compass',2007),("Cirque du Freak: The Vampire's Assistant",2009),('Percy Jackson & the Olympians: The Lightning Thief',2010),('Percy Jackson: Sea of Monsters',2013),('The Perks of Being a Wallflower',2012),('Beautiful Creatures',2013),('The Mortal Instruments: City of Bones',2013),("Ender's Game",2013),('The Host',2013),('Vampire Academy',2014),('The Fault in Our Stars',2014),('The Giver',2014),('Paper Towns',2015),('The 5th Wave',2016),('Everything, Everything',2017),('The Darkest Minds',2018),('Mortal Engines',2018),('Love, Simon',2018),('The Hate U Give',2018),("To All the Boys I've Loved Before",2018),('To All the Boys: P.S. I Still Love You',2020),('To All the Boys: Always and Forever',2021),('Chaos Walking',2021)]
series={}
for k,ts in S.items():
    L=[]
    for i,t in enumerate(ts):
        r=row(t); L.append(dict(t=t,y=int(r.year),n=int(r.n),w=float(r.wmean),a=round(float(r.amean),3),pol=round(float(r.pol),4),d=[int(r[c]) for c in R],part=i+1,g=(r.genres if isinstance(r.genres,str) else '')))
    series[k]=L
oth=[]
for t,y in OTH:
    r=row(t,y); oth.append(dict(t=t,y=int(r.year),n=int(r.n),w=float(r.wmean),g=(r.genres if isinstance(r.genres,str) else '')))
# funnel
df['ln']=np.log10(df.n)
edges=np.linspace(np.log10(25000),np.log10(df.n.max()+1),13)
bands=[]
for i in range(12):
    s=df[(df.ln>=edges[i])&(df.ln<edges[i+1]+(1e-9 if i==11 else 0))]
    bands.append(dict(x0=float(edges[i]),x1=float(edges[i+1]),k=int(len(s)),p10=float(s.wmean.quantile(.1)),p50=float(s.wmean.quantile(.5)),p90=float(s.wmean.quantile(.9))))
funnel=[[t,int(y),int(n),float(w),(g if isinstance(g,str) else '')] for t,y,n,w,g in zip(df.title,df.year,df.n,df.wmean,df.genres)]
# distribution median film
share=df[R].div(df.n,axis=0)
med=[float(x) for x in share.median()]
bins=[25e3,50e3,100e3,250e3,500e3,1e6,1e12]
lab=['25–50 tn','50–100 tn','100–250 tn','250–500 tn','0,5–1 milj.','över 1 milj.']
df['b']=pd.cut(df.n,bins,right=False,labels=lab)
tab=df.groupby('b',observed=True).agg(k=('n','size'),sd=('wmean','std'),med=('wmean','median')).reset_index()
tab=[dict(b=r.b,k=int(r.k),sd=round(float(r.sd),2),med=float(r.med)) for r in tab.itertuples()]
yr=df.groupby('year').apply(lambda d: spearmanr(d.ln,d.wmean)[0] if len(d)>20 else np.nan).dropna()
yr=yr[yr.index>=2000]
stats=dict(N=len(df),polmed=float(df.pol.median()),rho=float(spearmanr(df.ln,df.wmean)[0]),rho_yr_min=float(yr.min()),rho_yr_max=float(yr.max()),nyears=len(yr),ymin=int(yr.index.min()),ymax=int(yr.index.max()),
 maxn=int(df.n.max()))
import json as _j
G=_j.load(open('genre.json'))
json.dump(dict(genre=G,series=series,oth=oth,funnel=funnel,bands=bands,med=med,tab=tab,stats=stats),open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print(stats); print(tab); print(med)
print(len(json.dumps(funnel)))

"""Räknar om sidans IMDb-siffror direkt från rådata och kontrollerar den renderade sidan (Playwright)."""
import json, pathlib, sys, tempfile, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # så att build hittas även med python -I
from playwright.sync_api import sync_playwright
from build import ladda, html, ROT
df=ladda()
def g(t,y=None):
    m=df[df.title==t]; 
    if y: m=m[m.year==y]
    assert len(m)==1,t; return m.iloc[0]
bad=[]
def chk(name,got,exp,tol=0):
    ok=abs(got-exp)<=tol if isinstance(exp,(int,float)) else got==exp
    print(('OK  ' if ok else 'DIFF'),name,got,exp)
    if not ok: bad.append(name)
HP=[g(t).n for t in ["Harry Potter and the Sorcerer's Stone","Harry Potter and the Chamber of Secrets","Harry Potter and the Prisoner of Azkaban","Harry Potter and the Goblet of Fire","Harry Potter and the Order of the Phoenix","Harry Potter and the Half-Blood Prince","Harry Potter and the Deathly Hallows: Part 1","Harry Potter and the Deathly Hallows: Part 2"]]
idx=[100*x/HP[0] for x in HP]
chk('HP min idx 2-7',round(min(idx[1:7])),69); chk('HP max idx 2-7',round(max(idx[1:7])),81); chk('HP8',round(idx[7]),110); chk('HP8 votes k',HP[7]//1000,1030,1); chk('HP1 k',HP[0]//1000,937)
hg=[g(t) for t in ['The Hunger Games','The Hunger Games: Catching Fire','The Hunger Games: Mockingjay - Part 1','The Hunger Games: Mockingjay - Part 2']]
for i,e in enumerate([100,72,50,38]): chk(f'HG idx{i+1}',round(100*hg[i].n/hg[0].n),e)
chk('HG1 votes > all HP',int(hg[0].n>max(HP)),1)
for nm,ts,e in [('TW',['Twilight','The Twilight Saga: New Moon','The Twilight Saga: Eclipse','The Twilight Saga: Breaking Dawn - Part 1','The Twilight Saga: Breaking Dawn - Part 2'],[100,61,53,52,54]),('DV',['Divergent','The Divergent Series: Insurgent','The Divergent Series: Allegiant'],[100,52,28]),('MR',['The Maze Runner','Maze Runner: The Scorch Trials','Maze Runner: The Death Cure'],[100,55,34])]:
    v=[g(t).n for t in ts]
    for i,x in enumerate(e): chk(f'{nm} idx{i+1}',round(100*v[i]/v[0]),x)
for i,e in enumerate([0.140,0.153,0.095,0.089]): chk(f'HG pol{i+1}',round(hg[i].pol,3),e)
chk('HG ballad pol',round(g('The Hunger Games: The Ballad of Songbirds & Snakes').pol,3),0.109)
chk('median pol',round(df.pol.median(),3),0.105)
b=g('The Hunger Games: The Ballad of Songbirds & Snakes'); chk('ballad w',b.wmean,6.6); chk('ballad k',b.n//1000,176)
u=g('Uglies'); chk('uglies w',u.wmean,4.7); chk('uglies k',u.n//1000,36)
# >1M min rating, bins
big=df[df.n>1e6]; print('>1M min rating',big.wmean.min(),'count<6',(big.wmean<6).sum(),'n',len(big))
# genre sci-fi pol and HG vs scifi
e=df[df.genres.notna()].assign(gn=lambda d:d.genres.str.split(',')).explode('gn')
print('SciFi pol',e[e.gn=='Sci-Fi'].pol.mean())
# se
print('median se 25-50k',(df[(df.n<50000)].sd/np.sqrt(df[(df.n<50000)].n)).median())
# YA wave recompute: parse DOM numbers (inbäddad kopia av sidan så att file:// fungerar)
sida=pathlib.Path(tempfile.mkdtemp())/'index.html'; sida.write_text(html((ROT/'ya-data.json').read_text(encoding='utf-8'),True),encoding='utf-8')
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page(); pg.goto(sida.as_uri()); pg.wait_for_timeout(500)
    print(pg.inner_text('#wave-p')); print(pg.inner_text('#gen-p')); print(pg.inner_text('#funnel-p')[:420])
    br.close()
# wave independent
D=json.load(open(ROT/'ya-data.json'))
from collections import defaultdict
ys=defaultdict(lambda:[0,0])
titles=[(f['t'],f['y']) for k,L in D['series'].items() for f in L if f['y']<=2021]+[(f['t'],f['y']) for f in D['oth'] if f['y']<=2021]
for t,y in titles:
    r=g(t,y); ys[y][0]+=r.n; ys[y][1]+=1
for y in (2014,2016,2017,2018): print(y,round(ys[y][0]/1e6,3),ys[y][1])
print('count',len(titles))
print('gross ratios',677.9/80,348.3/34,650.5/677.9,81.7/102.4)
print('DIFFS:',bad)

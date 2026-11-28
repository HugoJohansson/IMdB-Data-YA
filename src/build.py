"""Bygger sidan: IMDb-rådata i data/ -> ya-data.json (och index.html).

    python build.py            index.html hämtar ya-data.json (kräver webbserver)
    python build.py --inline   datan bäddas in i index.html (fungerar som enskild fil)

verify.py importerar ladda() härifrån. Rådatan ingår inte i repot, se data/README.md.
"""
import glob, json, pathlib, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROT = pathlib.Path(__file__).resolve().parent.parent
R = [f'r{i}' for i in range(1, 11)]  # kolumner för röstfördelningen 1-10


def ladda():
    """Läser filmfilen + genrefilen och slår ihop dem (genres NaN om genre saknas)."""
    f = glob.glob(str(ROT / 'data/Movies_on_IMDb_with_over_25_000_votes*.txt'))[0]
    df = pd.read_csv(f, sep='\t', encoding='utf-8-sig')
    df.columns = ['title', 'code', 'year'] + R + ['n', 'wmean', 'amean', 'diff', 'sd']
    for c in ['year', 'n', 'wmean', 'amean', 'diff', 'sd']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    g = pd.read_csv(ROT / 'data/imdb_genres_25k.tsv', sep='\t', encoding='utf-8-sig', na_values='\\N')
    df = df.merge(g[['tconst', 'genres', 'runtimeMinutes']], left_on='code', right_on='tconst', how='left')
    df['pol'] = (df.r1 + df.r10) / df.n  # polarisering: andel röster som är 1 eller 10
    return df


def genre_str(x):
    return x if isinstance(x, str) else ''


def genrestatistik(df):
    """Genrernas andel per år 2005-2022 och rangordning efter medelbetyg."""
    mm = df[df.genres.notna()]
    e = mm.assign(genre=mm.genres.str.split(',')).explode('genre')
    yrs = list(range(2005, 2023))
    tot = mm.groupby('year').size()
    G = ['Drama', 'Romance', 'Horror', 'Sci-Fi', 'Fantasy', 'Adventure']
    share = {g: [round(float(((e.genre == g) & (e.year == y)).sum() / tot[y] * 100), 1) for y in yrs] for g in G}
    t = e.groupby('genre').agg(films=('n', 'size'), w=('wmean', 'mean'), med=('n', 'median'), pol=('pol', 'mean')).reset_index()
    t = t[t.films >= 30].sort_values('w', ascending=False)
    rank = [dict(g=r.genre, k=int(r.films), w=round(float(r.w), 2), med=round(float(r.med) / 1000), pol=round(float(r.pol), 3)) for r in t.itertuples()]
    return dict(yrs=yrs, share=share, cnt=[int(tot[y]) for y in yrs], rank=rank, unm=int(df.genres.isna().sum()), N=len(mm))


SERIER = {
    'HP': ["Harry Potter and the Sorcerer's Stone", 'Harry Potter and the Chamber of Secrets', 'Harry Potter and the Prisoner of Azkaban', 'Harry Potter and the Goblet of Fire', 'Harry Potter and the Order of the Phoenix', 'Harry Potter and the Half-Blood Prince', 'Harry Potter and the Deathly Hallows: Part 1', 'Harry Potter and the Deathly Hallows: Part 2'],
    'HG': ['The Hunger Games', 'The Hunger Games: Catching Fire', 'The Hunger Games: Mockingjay - Part 1', 'The Hunger Games: Mockingjay - Part 2', 'The Hunger Games: The Ballad of Songbirds & Snakes'],
    'TW': ['Twilight', 'The Twilight Saga: New Moon', 'The Twilight Saga: Eclipse', 'The Twilight Saga: Breaking Dawn - Part 1', 'The Twilight Saga: Breaking Dawn - Part 2'],
    'DV': ['Divergent', 'The Divergent Series: Insurgent', 'The Divergent Series: Allegiant'],
    'MR': ['The Maze Runner', 'Maze Runner: The Scorch Trials', 'Maze Runner: The Death Cure'],
}
OVRIGA = [('Eragon', 2006), ('The Golden Compass', 2007), ("Cirque du Freak: The Vampire's Assistant", 2009), ('Percy Jackson & the Olympians: The Lightning Thief', 2010), ('Percy Jackson: Sea of Monsters', 2013), ('The Perks of Being a Wallflower', 2012), ('Beautiful Creatures', 2013), ('The Mortal Instruments: City of Bones', 2013), ("Ender's Game", 2013), ('The Host', 2013), ('Vampire Academy', 2014), ('The Fault in Our Stars', 2014), ('The Giver', 2014), ('Paper Towns', 2015), ('The 5th Wave', 2016), ('Everything, Everything', 2017), ('The Darkest Minds', 2018), ('Mortal Engines', 2018), ('Love, Simon', 2018), ('The Hate U Give', 2018), ("To All the Boys I've Loved Before", 2018), ('To All the Boys: P.S. I Still Love You', 2020), ('To All the Boys: Always and Forever', 2021), ('Chaos Walking', 2021)]


def bygg_data(df):
    def rad(t, y=None):
        m = df[df.title == t]
        if y:
            m = m[m.year == y]
        assert len(m) == 1, (t, len(m))
        return m.iloc[0]

    series = {k: [dict(t=t, y=int(r.year), n=int(r.n), w=float(r.wmean), a=round(float(r.amean), 3), pol=round(float(r.pol), 4),
                       d=[int(r[c]) for c in R], part=i + 1, g=genre_str(r.genres))
                  for i, t in enumerate(ts) for r in [rad(t)]] for k, ts in SERIER.items()}
    oth = [dict(t=t, y=int(r.year), n=int(r.n), w=float(r.wmean), g=genre_str(r.genres)) for t, y in OVRIGA for r in [rad(t, y)]]

    # tratten: betyg mot antal röster, tolv band på log10(röster)
    ln = np.log10(df.n)
    kant = np.linspace(np.log10(25000), np.log10(df.n.max() + 1), 13)
    bands = []
    for i in range(12):
        s = df[(ln >= kant[i]) & (ln < kant[i + 1] + (1e-9 if i == 11 else 0))]
        bands.append(dict(x0=float(kant[i]), x1=float(kant[i + 1]), k=int(len(s)),
                          p10=float(s.wmean.quantile(.1)), p50=float(s.wmean.quantile(.5)), p90=float(s.wmean.quantile(.9))))
    funnel = [[t, int(y), int(n), float(w), genre_str(g)] for t, y, n, w, g in zip(df.title, df.year, df.n, df.wmean, df.genres)]

    # röstfördelning för medianfilmen och spridning per röstintervall
    med = [float(x) for x in df[R].div(df.n, axis=0).median()]
    lab = ['25–50 tn', '50–100 tn', '100–250 tn', '250–500 tn', '0,5–1 milj.', 'över 1 milj.']
    df = df.assign(b=pd.cut(df.n, [25e3, 50e3, 100e3, 250e3, 500e3, 1e6, 1e12], right=False, labels=lab))
    tab = df.groupby('b', observed=True).agg(k=('n', 'size'), sd=('wmean', 'std'), med=('wmean', 'median')).reset_index()
    tab = [dict(b=r.b, k=int(r.k), sd=round(float(r.sd), 2), med=float(r.med)) for r in tab.itertuples()]

    rho_ar = df.assign(ln=ln).groupby('year').apply(lambda d: spearmanr(d.ln, d.wmean)[0] if len(d) > 20 else np.nan).dropna()
    rho_ar = rho_ar[rho_ar.index >= 2000]
    stats = dict(N=len(df), polmed=float(df.pol.median()), rho=float(spearmanr(ln, df.wmean)[0]),
                 rho_yr_min=float(rho_ar.min()), rho_yr_max=float(rho_ar.max()), nyears=len(rho_ar),
                 ymin=int(rho_ar.index.min()), ymax=int(rho_ar.index.max()), maxn=int(df.n.max()))
    return dict(genre=genrestatistik(df), series=series, oth=oth, funnel=funnel, bands=bands, med=med, tab=tab, stats=stats)


def runda(d, nd=6):
    """Avrundar flyttal som sidan bara visar eller ritar (brus under 1e-6 syns varken i text eller pixlar)."""
    if isinstance(d, float):
        return round(d, nd)
    if isinstance(d, dict):
        return {k: runda(v, nd) for k, v in d.items()}
    if isinstance(d, list):
        return [runda(v, nd) for v in d]
    return d


def html(js, inline):
    """Fyller mallen. Inbäddad JSON får inte innehålla </ (stänger script-taggen); annars hämtar sidan ya-data.json."""
    mall = (ROT / 'src/template.html').read_text(encoding='utf-8')
    return mall.replace('/*DATA*/', js.replace('</', '<\\/') if inline else 'null')


if __name__ == '__main__':
    inline = '--inline' in sys.argv[1:]
    data = bygg_data(ladda())
    data = {k: v if k == 'med' else runda(v) for k, v in data.items()}  # med styr stapelhöjder: avrundning ger ändrade antialias-pixlar
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    (ROT / 'ya-data.json').write_text(js, encoding='utf-8')
    (ROT / 'index.html').write_text(html(js, inline), encoding='utf-8')
    print(f"{len(data['funnel'])} filmer -> ya-data.json ({len(js) // 1000} kB), index.html ({'inline' if inline else 'hämtar ya-data.json'})")

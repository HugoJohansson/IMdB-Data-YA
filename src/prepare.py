"""Bygger data/dfg.pkl från IMDb-filerna i data/ (läggs inte i repot, se README)."""
import glob, pandas as pd
src = glob.glob('../data/Movies_on_IMDb_with_over_25_000_votes*.txt')[0]
df = pd.read_csv(src, sep='\t', encoding='utf-8-sig')
df.columns = ['title','code','year']+[f'r{i}' for i in range(1,11)]+['n','wmean','amean','diff','sd']
for c in ['year','n','wmean','amean','diff','sd']: df[c] = pd.to_numeric(df[c], errors='coerce')
g = pd.read_csv('../data/imdb_genres_25k.tsv', sep='\t', encoding='utf-8-sig', na_values='\\N')
m = df.merge(g[['tconst','genres','runtimeMinutes']], left_on='code', right_on='tconst', how='left')
m.to_pickle('../data/dfg.pkl'); print(len(m), 'filmer,', m.genres.isna().sum(), 'utan genre')

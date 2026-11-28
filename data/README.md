# Rådata (ingår inte i repot)

IMDb:s data får användas för personligt, icke-kommersiellt bruk och distribueras därför inte här. Lägg filerna i den här mappen:

1. `Movies_on_IMDb_with_over_25_000_votes_-_12_Jan_2026.txt`: alla filmer med över 25 000 röster, med röstfördelning 1–10 (ögonblicksbild 12 jan 2026).
2. `imdb_genres_25k.tsv`: `title.basics.tsv.gz` från [IMDb Non-Commercial Datasets](https://developer.imdb.com/non-commercial-datasets/), filtrerad till samma filmer (kolumnerna tconst, titleType, primaryTitle, startYear, runtimeMinutes, genres).

Filerna läses direkt av `src/build.py` (och `src/verify.py`); inga mellanfiler skapas.

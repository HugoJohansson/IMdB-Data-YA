# Varför YA-vågen dog

En datadriven scroll-berättelse om unga vuxna-filmatiseringarnas uppgång och fall: hur Harry Potter behöll sin publik medan Hunger Games, Divergent och Maze Runner tappade 46–72 % av sina IMDb-röster, och vad som hände i världen runt dem.

**Live:** https://hugojohansson.github.io/Imdb-data-YA/

![Skärmdump](docs/screenshot.png)

## Innehåll

1. Röster per del, indexerat mot seriens första film (scroll-diagram)
2. Vågen: YA-filmatiseringar per premiärår 2001–2021
3. Röster, betyg och biointäkt per del, samt startfilmernas intäkt mot budget
4. Genrerna runt vågen
5. Hunger Games under luppen: röstfördelning och polarisering
6. Världen runt Panem: tidslinje med samhällshändelser och kulturella signaler
7. Kvalitet eller popularitet? Betyg mot antal röster (urval, inte konvergens)
8. Återkomsten: Ballad of Songbirds & Snakes och Sunrise on the Reaping
9. Metod, begränsningar och källor

## Data och källor

- **IMDb:** 7 072 filmer med över 25 000 röster, ögonblicksbild 12 januari 2026, samt genrer från IMDb:s icke-kommersiella dataset. Rådata ingår inte, se `data/README.md`.
- **Biointäkter:** The Numbers och Box Office Mojo.
- **Övrigt:** OECD/FRED, Publishers Weekly, Circana, NPR med flera. Alla källor är länkade på sidan.

Alla siffror är beräknade från IMDb-filen eller hämtade från en länkad källa. Samband i tid redovisas som samband, inte orsak.

## Bygga om sidan

```bash
pip install pandas scipy
cd src
python prepare.py      # data/*.txt + data/*.tsv -> data/dfg.pkl
python gen_data.py     # genrestatistik -> genre.json
python build_data.py   # all diagramdata -> data.json
python build.py        # template.html + data.json -> ../index.html
python verify.py       # räknar om sidans IMDb-siffror från filen (kräver playwright)
```

`index.html` är en självständig fil: vanilla JavaScript och inline SVG, inga externa beroenden.

## Licens

Koden får användas fritt. IMDb-data omfattas av [IMDb:s villkor](https://developer.imdb.com/non-commercial-datasets/) för personligt, icke-kommersiellt bruk.

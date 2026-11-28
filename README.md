# Varför YA-vågen dog

En datadriven scroll-berättelse om unga vuxna-filmatiseringarnas uppgång och fall: hur Harry Potter behöll sin publik medan Hunger Games, Divergent och Maze Runner tappade 46–72 % av sina IMDb-röster, och vad som hände i världen runt dem.

**Live:** https://hugojohansson.github.io/IMdB-Data-YA/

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
python build.py            # rådata i data/ -> ../ya-data.json + ../index.html
python build.py --inline   # som ovan, men JSON bäddas in i index.html (en enskild fil)
python verify.py           # räknar om sidans IMDb-siffror från rådata (kräver playwright)
```

`src/build.py` läser rådatan, räknar fram all diagramdata och skriver `ya-data.json` i repots rot. `src/template.html` är sidans mall.

Utan `--inline` hämtar `index.html` datan med `fetch('ya-data.json')`, så sidan måste öppnas via en webbserver, även lokalt:

```bash
python -m http.server   # i repots rot, öppna sedan http://localhost:8000/
```

Med `--inline` fungerar `index.html` även som fil (file://). Det som publiceras på GitHub Pages är bygget utan `--inline` (index.html + ya-data.json).

Sidan är vanilla JavaScript och inline SVG, inga externa beroenden.

## Licens

Koden får användas fritt. IMDb-data omfattas av [IMDb:s villkor](https://developer.imdb.com/non-commercial-datasets/) för personligt, icke-kommersiellt bruk.

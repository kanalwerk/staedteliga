# Städteliga (@staedteliga)

Jeden Tag Stadt gegen Stadt: 15 Städte aus DE · AT · CH. Impressum: https://kanalwerk.github.io/staedteliga/impressum.html

- `pipeline/` – Skripte (Werkstatt + `spiel.py`, `tageslauf.py`, `spielplan.py`)
- `daten/` – Spielplan 2026/27, Themen-Matrizen, DACH-Karte (Natural Earth, gemeinfrei), Stadtfotos (`bilder.json`, Pixabay)
- `posts/<datum>/` – Tagesausgaben (Bilder, ohne Reel: Reels mit Musik nie in dieses öffentliche Repo)
- `verlauf.json` – Tagesverlauf (Spiel, Stand, Musik)

Tageslauf: `python3 pipeline/tageslauf.py <JJJJ-MM-TT> --repo . --musik ../musik`

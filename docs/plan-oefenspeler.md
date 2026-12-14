# Plan: eigen oefenspeler (in plaats van Coria)

Status: fase 1 gebouwd op branch `feat/oefenspeler` (14 december 2026). Nog niet
in `development`.

## Doel

Koorleden oefenen hun partij op de eigen site. Eerst hetzelfde als Coria;
daarna een notenbalk met melisma's en bindbogen en de tekst in VSA-notatie.

## Fase 1: hetzelfde als Coria (gebouwd)

`static/oefenspeler/`, gewone HTML en JavaScript, zonder Hugo en zonder
bouwstap. Aanroep: `oefenspeler/index.html?url=<MusicXML>`, dezelfde MusicXML
die nu naar Coria gaat.

| Bestand | Taak |
| ------- | ---- |
| `kern.js` | MusicXML lezen, herhalingen uitschrijven, tijd (getest met node) |
| `notenbalk.js` | gekozen partij tekenen (vervangbaar, zie fase 2) |
| `klank.js` | geluid; piano = opnamen van Inzet |
| `speler.js`, `index.html`, `speler.css` | bediening |
| `tekens.js` | sleutels en noten uit lettertype Leland (OFL) |

Aanwezig: partij kiezen, meeschuivende notenbalk met afspeellijn, Start, Stop,
Back to start, vorige/volgende maat, schuifbalk, Mark, Back to mark, eigen
partij dempen (vasthouden = even meeluisteren), volume eigen/andere partijen,
klank, tempo, transponeren, stereo, echo, volume, vibrato, octaaf, bewaren en
herstellen van instellingen, sneltoetsen als Coria, eigen bestand openen.

Niet overgenomen: Maak favoriet, Noteworthy-bestanden, Engels, de klank
"Experimenteel".

## Uitproberen zonder ander werk te raken

- Aparte kloon van deze branch, dan `python scripts\oefenspeler.py` en
  `http://127.0.0.1:18733/`. Leest alleen; poort verschilt van `serve` (18732).
- Of een los bestand: `python scripts\oefenspeler.py --proefpagina proef.html
  <mappen>`.
- Geen proefsite op gh-pages: die zit tegen de 1 GB.

Fase 1 voegt alleen nieuwe bestanden toe; er is geen bestaand bestand
gewijzigd.

## Fase 2: in de site

1. Knop **Oefenen** laat naar de eigen speler wijzen (eerst naast Coria, als
   "Oefenen (proef)"). Raakt `layouts/partials/oefenhoek-score-acties.html`.
2. Translitknoppen wisselen de MusicXML, zoals nu bij Coria.
3. Handleidingtekst.

## Fase 3: betere notenbalk

Niet een tweede notenzetter in JavaScript bouwen: de muziekrenderer
(VSA-tooling `eigen_svg.py`) tekent melisma-bogen en bindbogen al en merkt elke
noot (`data-voice`, `data-index`, `data-cx`). Nodig:

1. per noot de tijd meegeven (of een lijstje tijd -> plaats naast de svg);
2. een vorm die bij het oefenen past (een stem, meeschuiven);
3. VSA-tekens in de lyrics.

`notenbalk.js` wordt dan vervangen; de rest blijft.

## Open

- Wanneer Coria weg mag.
- Uitvoeringsaanwijzingen die geen herhalingsteken zijn (bv. D.C. al Fine)
  worden, net als bij de mp3's, nog niet gespeeld.

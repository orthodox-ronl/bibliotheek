# Plan: eigen oefenspeler (in plaats van Coria)

Status: gebouwd en in `development` (PR #299, #301, #302, #303; stand 15 december 2026).
Het plan hieronder is het oorspronkelijke ontwerp met de stand per ronde. Volgende stap: Coria
slopen (overdracht staat in de hoofdmap van orthodox-ronl).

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
herstellen van instellingen, sneltoetsen als Coria, eigen bestand openen,
Inzet ([schermpartituur](specs/schermpartituur.md) §2.4), mute per andere stem,
en de afwijking in hele tonen op de knop Afspelen.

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

## Stand na de tweede ronde (2026-12-14)

Gedaan: Nederlandse knoppen; stemkeuze S A T B in het speelscherm; stilstaande
regels met meelopende markering (in plaats van de schuivende balk); mijn stem of
alle stemmen; transliteratie (Nls→Кирл, Ксл→Latn); uitleg per knop en een
handleiding in de speler; herhaling, 1e/2e slot, segno, D.S./D.C. al Fine en al
Coda, met de "weg door het stuk" om sprongen te oefenen.

Nog niet: +VSA (de tekens zitten niet in de MusicXML); fermate, adem en cesuur
klinken niet anders; de handleiding als pagina op de site (fase 2).

De partituurvorm (met sprongtekens) is nog geen product van de site. Voor het
oefenvoorbeeld staat hij met de hand gemaakt in `static/oefenspeler/voorbeeld/`.

## Stand na de derde ronde (2026-12-14)

- Noten zoals in de partituur (verbonden stukken samengevoegd), maatnummers.
- +VSA: de tekens en de strofe-einden komen uit de `.vsa`-bron, gelezen door
  VSA-tooling (`scripts/oefenspeler.py`, `<bestand>.vsa.json`). Op de site is dat
  nog geen product (fase 2).
- Per uitvoeringsvorm gaat meerstemmig voor eenstemmig.
- Instellingen in een paneel "Geluid en tempo"; ze worden vanzelf bewaard.
- Bekend: het eenstemmige `.vsa.mxl` van VSA-tooling heeft fouten in de
  koppelstreepjes; de speler herstelt ze met de `.vsa`-bron.

## Stand na de vierde ronde (2026-12-14)

- Drie menu's (Mijn stem, Muziek, Afspeelopties) met − / + zoals bij Inzet;
  echo en vibrato zijn vervallen. Extra knop "Andere stemmen dempen".
- Markeer zet een vlaggetje in de notenbalk; × of een tik erop wist het.
- VSA: bij een melisma staat elk teken boven/onder zijn eigen noot, getekend
  zoals `svg_glyphs.py` van VSA-tooling (`_.` = hele streep met halve eronder).
- Transliteratie: in een `.translit.mxl` telt elke partijgroep na de eerste,
  ook "(ksl)".
- Oranje flits bij een oplichtende rust hersteld.

## Stand na de vijfde ronde (2026-12-14)

- Knoppen heten 'Oefenpartij', 'Weergave', 'Afspelen'; '+VSA' heet '+Streepjes'.
- Onder 'Oefenpartij' regelt "Wie hoor ik het hardst?" de verhouding tussen de
  eigen stem en de rest.
- Instrumenten van Inzet erbij (opnamen uit `static/inzet-klanken`; orgel, fluit
  en stemfluit nagemaakt in de browser).
- Willekeurig aantal stemmen met willekeurige namen (dubbele namen genummerd).
- Uitleg in gewone taal (je-vorm), zonder vaktermen waar dat kan.

## Ronde 6

- Sprongvakjes gaan precies naar de genoemde maat (geen aanloop meer).
- Ook op een smal scherm staan standaard alle stemmen in beeld.
- Uitvoeringstekens: sterkte, cresc./dim., orgelpunt, rit./accel./a tempo,
  staccato, tenuto, accent, adem, cesuur, herhalen met `times`.
- Testpartituur bovenaan de lijst (`scripts/maak_oefen_testpartituur.py`).
- Open: een notatie voor n keer herhalen in `.mvsa` (besluit nodig).

## Ronde 7: de speler in de site

- De speler is een gewone sitepagina (`/oefenspeler/`, `layouts/_default/oefenspeler.html`,
  markup in `layouts/partials/oefenspeler-body.html`) onder de eigen navigatiebalk;
  het kopje 'Oefenen voor zangers' is weg. De proefserver (`scripts/oefenspeler.py`)
  maakt van dezelfde markup een losse pagina.
- Het ♪-menu van elk catalogusstuk met MusicXML heeft **Oefenspeler** (voorkeursbron,
  gewone of translit-MusicXML, streepjes) en elk `::: vsa`-blok heeft een knop.
- `scripts/oefenspeler_gegevens.py` (aangeroepen door `fingerprint_musicxml.py`) maakt
  bij elke build `static/oefenspeler/lijst.json` en `vsa/*.json` (niet in git);
  `sync_inline_vsa.py` doet dat voor de blokken.
- Keuzepagina: Catalogus > Speciaal > Oefenspeler (`content-source/overzichten/speciaal/oefenspeler.md`):
  bovenaan een eigen `.mxl` uploaden, daaronder de zoekbare lijst van alle oefenbare stukken.
  `/oefenspeler/` zonder `?url=` stuurt daarheen door (zangers zien nooit een lijst).
- Zoekvenster: bij elk resultaat met MusicXML een knop **Oefen** (`oefen` in `static/zoek/index.json`,
  uit `static/oefenspeler/lijst.json`).

## Ronde 9

- ♪-menu: Coria heet nu **Oefenen (Coria)**.
- De speler gebruikt de partituurgetrouwe `.mvsa.from-ir.musicxml` (bogen, binders, volta's,
  tekens) als die er is (`partituur=` in het adres, `partituur` in `lijst.json` en in de
  zoekindex); anders de afspeelversie. Lettertype van de tekst: DejaVu Sans, zoals in de partituur.
- Kop = titel zoals in de catalogus (`titel=`), balk = `Terug / <catalogus-id> / titel`
  (`cat=`, link naar het stuk), vanaf een koormap ook `Uit: <koormap>` (`vanaf=`, `vanafurl=`).
- Keuzepagina: eigen bestand + het zoekformulier van de catalogus met `data-alleen-oefen`.

## Ronde 11: de weergave van de site (2026-12-15)

De speler toont nu dezelfde SVG als het {}-menu van de site (`static/oefenspeler/notenbalk-svg.js`,
contract VSA-tooling `docs/formats/eigen-partituur-svg.md`), met de eigen balk (`notenbalk.js`) als
terugval (eigen bestand, geen plaatje, andere indeling).

- Koppeling speler <-> plaatje: stemletter, maat (`data-measure`) en begin/duur in kwartnoten (`data-q`, `data-dq`).
- Enige uitzondering op het contract: recite. De site vouwt die samen tot een brevis (S8); de speler heeft een
  noot per lettergreep nodig. `build_scherm_svg.py` maakt daarom naast het gewone plaatje een `*.oefen.svg`
  (optie `recite_per_lettergreep` in VSA-tooling), alleen waar het gewone plaatje een recite bevat.
- De speler krijgt de plaatjes via `&svg=` (en `&oefen=1`) in de link van `oefenhoek-score-acties.html`.
- Nog te doen na het mergen van de tooling-PR: `vsa-tooling.pin` ophogen.

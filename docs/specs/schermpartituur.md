# Schermpartituur (lookafspraken)

Normatief voor hoe **muziek op het scherm** eruit moet zien in de
bibliotheek-site (catalogusblad en koormap-slot via `bieb` / `muziek`).
Doel: beheerders en bouwers toetsen dezelfde checklist; QA vóór
`development` → `main` gebruikt dit document.

**Eén pakket voor beide schermgeneratoren:** SVG (default; MuseScore/
`mvsa svg`, VSA-SVG, mscz-SVG) én OSMG/OSMD (Score-IR → from-ir MusicXML),
geschakeld via het **{}**-menu. Semantiek + deze lookregels zijn bindend;
pixel-perfecte gelijkheid tussen de ketens is dat niet (besluit 2).
Tijdelijk: enkele cue-/centreer-regels zijn alleen voor OSMD bindend zolang
scherm-SVG via MuseScore loopt (§4.2–4.3); daarna weer voor beide.

Beheerder-taal en shortcodes: [koormap-paginataal.md](koormap-paginataal.md).
Productketens: [publicatiecontrole.md](../publicatiecontrole.md),
[tooling-koppeling.md](../tooling-koppeling.md)
(§Canoniek in de catalogus).
Print-/export-contracten (S8, melisma, layout, Contract-skelet): VSA-tooling
[contract-index](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/contract-index.md)
— hier geen parallelle checklist. Relevante formatpagina’s:

| Schermketen               | Tooling-formatcontract                                                                                                                                                                     |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| VSA-SVG                   | [vsa-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/vsa-svg.md)                                                                                                  |
| Partituur-SVG (`muziek`)  | [mvsa-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/mvsa-svg.md) · [mscz](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/mscz.md) (layout) |
| OSMD (Score-IR → from-ir) | [score-ir](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/score-ir.md) · [from-ir](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/from-ir.md)    |
| Translit-SVG-knoppen      | [translit-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/translit-svg.md)                                                                                        |
| Leesbaarheid / R\* / S8   | [mscz-leesbaarheid](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/mscz-leesbaarheid.md) · checklists                                                                 |

Implementatie OSMD: `static/js/score-osmd.js` (moet dit document volgen).
Console-check (klembord → chat, geen jargon):
[OSMD diagnose](../guides/schermpartituur-osmd-diagnose.md).
SVG-export (titel uit, Source Sans 3, cues, …): VSA-tooling-stap
`mvsa svg` / layout `muziek` — niet in deze repo.

Speelplan-syntax en prioriteiten: niet hier dupliceren; zie
[VSA-tooling — speelplan](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/specification-mvsa/speelplan.md).
Bladvorm op scherm: §4.4 hieronder.

---

## 1. Scherm versus print/download

| Kanaal                | Bedoeling                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Scherm**            | Doorlopende partituur om mee te lezen/oefenen in de browser. Geen A4-bladkaders als primaire look. Translit-icoonknoppen wisselen sibling-SVG’s (vorm A); niet via OSMG.                                                                                                                                                                                                                                                                                             |
| **Download (pagina)** | Nav **download-icoon** (pijl omlaag): `index.md.pdf` (translit uit), of `index.md.translit-latn.pdf` / `index.md.translit-cyrl.pdf` (één knop), of `index.md.translit-beide.pdf` (beide knoppen; hybride UV → uit `.translit.svg`, anders per UV de enkelvoudige sibling). Geen score-knoppen naar product-`.vsa.pdf` / `.mvsa.pdf`. Hosting: lokaal in de build als aanwezig, anders R2 `development/` (override) of `production/` — [pdf-r2.md](../plans/pdf-r2.md). Welke translit-PDF’s het icoon kent, volgt uit de translit-SVG’s van de stukken op de pagina, niet uit lokale PDF-bestanden. |

**Gebreken-markering (bibliotheek-laag):** als de *effectieve* markering
aan staat (`gebreken: true` op leaf, variant-`_index` of
zangstuk-`_index`, met overerving; dichtstbijzijnde expliciete waarde
wint), toont het scherm een rode banner met de vaste tekst «Gebreken -
niet als definitief gebruiken»; `index.md.pdf` (en translit-PDF’s)
krijgen een watermark; sibling-SVG’s krijgen na `products` een
stempelgroep (`id="bibliotheek-gebreken-stempel"`). Dat is **geen**
wijziging van het VSA-tooling-contract voor kale muziek-SVG — alleen een
consumer-nabewerking. Handleiding:
[Status en check](../../content-source/handleiding/publiceren/2-status-en-check.md).

Op het scherm forceert het onderdeel `muziek` **geen** paginatitel. Titels
horen bij de Hugo-pagina (catalogus-H1) of bij koormap-`kop` / Markdown.

---

## 2. Welk plaatje op het scherm

### 2.1 Weergave: VSA of partituur

Een uitvoeringsvorm kan twee schermplaatjes hebben. De laatste
bronextensie in de bestandsnaam bepaalt de soort; welke uit welke is
gemaakt doet er niet toe.

| Weergave      | Op scherm                                                                        |
| ------------- | -------------------------------------------------------------------------------- |
| **vsa**       | `{stam}.vsa.svg` of `{stam}.mvsa.vsa.svg` (streepjesnotatie); altijd SVG         |
| **partituur** | `{stam}.mvsa.svg` / `.vsa.mvsa.svg` / `.mscz.svg`; OSMG mag (from-ir)            |

VSA staat voor Vereenvoudigde Slavische Accentnotatie.

**Eerste keuze**, in deze volgorde:

1. `weergave="…"` op `bieb` / `muziek` (koormap);
2. frontmatter `weergave: …` in de blad-`index.md` van de uitvoeringsvorm;
3. anders `vsa`.

De waarde is `vsa` of `partituur`; iets anders is een bouwfout. Wie
uitdrukkelijk een weergave vraagt die ontbreekt terwijl de andere er wel
is, krijgt ook een bouwfout. Zonder uitdrukkelijke keuze toont de site wat
er is.

Zijn **beide** er, dan staat naast **♪** de knop **VSA | Partituur**
(catalogus én koormap). De keuze van de lezer geldt voor dat ene
muziekstuk, zolang de pagina open is; er wordt niets onthouden.
Implementatie: `static/js/score-scorebron.js`.

Translit-knoppen en ♪ (Coria / Beluisteren) blijven werken. Ontbreekt in
een translit-stand de gekozen weergave, dan blijft de andere zichtbaar.

**Download volgt de keuze.** `pdf.cmd` maakt per combinatie van wisselbare
stukken een kant-en-klare PDF; de pagina-download (nav-pijl) wijst naar de
PDF die bij de knoppen past (niets daarvan wordt onthouden na herladen).

- De standaardkeuze van het blad blijft `index.md.pdf` (plus translit).
- Elke andere keuze: `index.md.weergave-<letters>.pdf` (en
  `….translit-<stand>.pdf`), met één letter `v` (VSA) of `p` (partituur) per
  wisselbaar stuk in documentvolgorde.
- Wisselbaar: `muziek` (geen `@sectie`) waarvan de catalogusmap zowel een
  VSA- als een partituur-SVG heeft. `scripts/weergave.py` en
  `bieb-score.html` volgen dezelfde regel.
- **Grens: 4 wisselbare stukken per pagina** (16 combinaties). Daarboven
  bouwt `pdf.cmd` alleen de standaard-PDF, volgt de download de keuze niet,
  geeft Hugo een waarschuwing en meldt `check` een probleem. Wordt de grens
  geraakt: eerst opnieuw overleggen, niet stilzwijgend verhogen.

### 2.2 Tekenketen: SVG ↔ OSMG

Op **catalogus**-bladen: in **{}** ook **Bronnen** (brontekst) en de
wisselknop **OSMG** / **SVG**. Op **koormap** alleen als er iets te
wisselen valt (geen Bronnen-lijst). Default tekenketen is
SVG. Keuze in `localStorage` (`bibliotheek-schermstand`), **sitebreed**
([`bieb-score.html`](../../layouts/partials/bieb-score.html) +
`static/js/score-schermstand.js`).

| Stand             | Bron op scherm                                                                                                                                                                                                             |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **SVG** (default) | Sibling van de actieve weergave: `{stam}.mvsa.svg` / `.vsa.mvsa.svg` / `.vsa.svg` / `.mscz.svg` (geen ketting `*.mvsa.mscz.svg`); anders legacy bladermap-SVG. Met actieve translit-knop: bijbehorende `.translit-*.svg`. |
| **OSMG**          | Sibling `{stam}.….from-ir.musicxml` (alleen bij weergave **partituur**) via OpenSheetMusicDisplay (`score-osmd.js`) — experimenteel; **geen** productiepad voor translit.                                                 |

Geen automatische wissel tussen SVG en OSMG (ook niet bij S8-recite of bij
translit-knoppen). Ontbreekt het product voor de gekozen SVG/OSMG-stand,
dan een korte melding — niet stiekem de andere keten.

**Translit** (nav: icoonknoppen **Ксл→Latn** en **Nls→Кирл**,
onafhankelijk; default beide uit):
sitebreed in `localStorage` (waarden en bestandsnamen: `latn` =
Latijns schrift, `cyrl` = Cyrillisch schrift). Bouwen: `products --kinds vsa` /
`mvsa` + `pdf.cmd`. (``.mscz`` als notatiebron krijgt via
bibliotheek-products **geen** translit-SVG-siblings.)

**Vorm per bronsoort:** bij `.vsa` vervangt de transliteratie in
`.translit-latn.svg` / `.translit-cyrl.svg` de brontekst (geen tweede regel;
`vsa svg --translit-alleen`). Bij `.mvsa` staat ze onder de brontekst. De
hybride `.translit.svg` houdt bij beide twee regels. Een vast schrift op één
plek (los van de knoppen): `schrift=` in
[koormap-paginataal](koormap-paginataal.md).

**Productmatrix per bron** (``.vsa`` / ``.mvsa``). Of een bron Nederlands, Kerkslavisch of
hybride is, volgt alleen uit de **gezongen tekst**: stemregels, frontmatter,
commentaar en passages in een andere taal (`@taal ro`) tellen niet mee
(VSA-tooling `translit_modi_for_source`). Siblings die niet (meer) bij de bron
horen, wist de translit-synchronisatie.

| Bron                            | Wel                                                                | Niet                                 |
| ------------------------------- | ------------------------------------------------------------------ | ------------------------------------ |
| Puur Nederlands                 | kale + `.translit-cyrl.svg`                                         | `.translit-latn.svg`, `.translit.svg` |
| Puur Kerkslavisch               | kale + `.translit-latn.svg`                                         | `.translit-cyrl.svg`, `.translit.svg` |
| Hybride (beide talen)           | kale + `.translit-latn.svg` + `.translit-cyrl.svg` + `.translit.svg` | —                                    |

**Knop → SVG:**

| Knopstand      | Puur Nederlands     | Puur Kerkslavisch   | Hybride             |
| -------------- | ------------------- | ------------------- | ------------------- |
| uit            | kale                | kale                | kale                |
| alleen Ксл→Latn | kale                | `.translit-latn.svg` | `.translit-latn.svg` |
| alleen Nls→Кирл | `.translit-cyrl.svg` | kale                | `.translit-cyrl.svg` |
| beide knoppen  | `.translit-cyrl.svg` | `.translit-latn.svg` | `.translit.svg`     |

**Fallback:** ontbreekt de sibling voor de actieve stand, toon de kale
SVG van die uitvoeringsvorm — niet «missing». Op een koormap met aparte
NL- én Ksl-UVs naast elkaar: elke UV volgt de tabel hierboven (geen
per-UV `.translit.svg`).

Implementatie: [`layouts/partials/bieb-score.html`](../../layouts/partials/bieb-score.html);
products: `scripts/translit_svg_products.py`; regressie:
`scripts/test_bieb_score_translit_views.py`.

Alleen als **beide** schermproducten ontbreken:

1. **Tekstblad** — `{stam}.tekstblad.scherm.html` als die er is (VSA als SVG), anders body van `{stam}.tekstblad.md`
2. **PDF op scherm** — nood-fallback

Coria (`.mxl` / Oefenen) en audio horen **niet** bij de schermlook; die zitten
in tip-icoon **♪**.

Beide ketens volgen hetzelfde lookpakket in §4. Verschil is alleen *hoe* de
tekening tot stand komt — met één **tijdelijke** uitzondering: een paar
cue-/centreer-regels zijn nu alleen bindend voor OSMD (§4.2–4.3), zolang
scherm-SVG via MuseScore loopt.

### 2.3 Blad-PDF: tekst en accenttekens op hun plaats

In de blad-PDF staat elke lettergreep **op dezelfde plaats ten opzichte van de
hoogte- en lengtetekens als op het scherm**: hoogtetekens vlak boven de tekst,
lengtetekens eronder en nooit erdoorheen.

- Wie tekst uit een SVG apart op de PDF-pagina zet (lettertype), telt alle
  `transform`s van het element en zijn ouders mee. Dat geldt ook voor het
  berekenen van snijpunten tussen regels. Een onbekende `transform` is een
  fout, niet iets om over te slaan.
- Muziekplaatjes worden gemaakt met `vsa-tool[rendering]` (Pillow); zonder
  die meting kunnen lettergrepen over elkaar vallen.
- **Verplichte controle** bij elke wijziging aan de SVG-naar-PDF-omzetting,
  de SVG-opmaak of de VSA-tooling-pin: `scripts/test_vsa_pdf_uitlijning.py`
  (draait ook in CI), plus één blad-PDF met `::: vsa` of een `.vsa.svg`
  **bekijken**.

---

### 2.4 Inzet (beginnoten laten horen)

Een koorleider kan per muziekstuk de beginnoten laten horen, zo nodig hoger
of lager dan genoteerd.

| Eis | Toelichting |
| --- | --- |
| Knop | **Inzet** met daarnaast het instelknopje (**±**, of de verschuiving), direct rechts van **VSA \| Partituur** (zonder die knop: rechts van **♪**), catalogus en koormap. Smal scherm met **VSA \| Partituur**: eigen regel direct eronder. Niet in print. |
| Vier stemmen | Als het stuk een `….from-ir.musicxml` heeft (bij `@sectie`: die van de sectie). Eerste klinkende noot per stem: deel 1 `voice` 1 = S, `voice` 2 = A; deel 2 `voice` 1 = T, `voice` 2 = B. Rusten tellen niet. |
| Alleen melodie | Alleen `.vsa` en geen from-ir: knop **Inzet 1 stem**, het paneel zegt dat alleen de melodie bekend is, en er klinkt één toon. De noot komt uit `data/inzet-melodie.json` (`scripts/build_inzet_melodie.py`, rekent met VSA-tooling; niet in git). |
| Partituur | Geen from-ir maar wel een `{stam}.mscz.mxl`: zelfde knop en keuzes. Vier delen = S, A, T, B; eerste klinkende noot van `voice` 1 per deel. De pagina leest de XML uit `static/inzet/` (`scripts/build_inzet_melodie.py` pakt de `.mxl` uit; niet in git). Gaat vóór «alleen melodie». |
| Geen knop | Partituur zonder `.mscz.mxl` (bijv. alleen `.print.mscz` met handmatige PDF) en zonder `.vsa`. |
| Klank | Volgorde S, A, T, B; elke toon standaard 0,5 s, 0,1 s stilte ertussen; A4 = 440 Hz. |
| Keuzes | Per regime (zie hieronder): **Toonhoogte** (per halve toon, hoogstens 12), **TB octaaf hoger** (standaard **aan**; alleen vierstemmig), **Volume** (Zeer zacht · Zacht · **Normaal** · Hard · Zeer hard; factor op de sterkte, nooit boven 1; het volume van het apparaat blijft de grens), **Toonlengte** (0,3 · **0,5** · 0,8 · 1,2 · 2 s) en **Klank** (**Orgel**, Fluit, Stemfluit door de browser gemaakt; Piano, Elektrische piano, Klavecimbel, Vibrafoon als opnamen). |
| Opnamen | `static/inzet-klanken/<map>/<midi>.mp3` met per map `LICENSE.txt` (herkomst, bewerking). Alleen de nodige bestanden van de gekozen klank worden opgehaald. Dichtstbijzijnde opname, afspeelsnelheid gecorrigeerd met de gemeten afwijking (`inzet-kern.js`). Laadt een opname niet, dan klinkt Orgel. Piano is CC BY 3.0: naamsvermelding in het paneel en op de startpagina; de andere zijn CC0. |
| Algemeen of dit stuk | Eén stel **algemene** keuzes voor alle stukken; een stuk (uitvoeringsvorm) kan **eigen** keuzes krijgen («Alleen voor dit stuk»). Wijzigen geldt voor wat bij dat stuk gekozen is. Eigen begint als kopie van algemeen; terug naar Algemeen wist de eigen keuzes. |
| Eigen zichtbaar | Knop oranje én het woord «eigen» erop. |
| Paneel | Van boven naar beneden: Algemeen / Alleen voor dit stuk, de inzetregel, TB octaaf hoger, dan onder elkaar Toonhoogte, Volume en Toonlengte, onderaan Klank. Trapsgewijze keuzes (Toonhoogte, Volume, Toonlengte) hebben dezelfde vorm: **−**, waarde, **+**, knoppen minstens 40 px hoog. Geen uitlegzinnen. Bij openen schuift de pagina zo nodig, zodat het paneel in beeld is. Sluit met Escape of een klik ernaast. |
| Inzetregel | Zelfde vorm als op de blad-PDF (§2.5), maar zoals het klinkt: met de gekozen toonhoogte en TB. Bijv. `F Dur:  A,F,C,F  (mi,do,so,do)`. |
| Onthouden | `localStorage` sleutel `bibliotheek-inzet` (`versie` 2): per apparaat en browser, niet gedeeld met het koor. Oudere opslag: toonhoogte, klank, lengte en volume blijven; TB krijgt de standaard. |
| Bediening | Nog eens klikken op **Inzet** stopt. Een andere **Inzet** of **Inzet** tijdens Beluisteren stopt wat al klinkt. |

Weergave (VSA/partituur), SVG/OSMG en translit veranderen de inzet niet.
De keuzes veranderen alleen de inzet, niet het blad, Oefenen of
Beluisteren. Implementatie: `static/js/inzet.js` en `static/js/inzet-kern.js`;
tests: `scripts/test_inzet_kern_js.py`, `scripts/test_build_inzet_melodie.py`.

---

### 2.5 Inzetregel op de blad-PDF

Boven elk muziekstuk dat op de blad-PDF in **VSA-notatie** staat, komt links
één kleine regel met de beginnoten zoals genoteerd: toonsoort, notennamen en
tussen haakjes de laddergraden.

| Eis | Toelichting |
| --- | --- |
| Tekst | `F Dur:  A,F,C-,F-  (mi,do,so-,do-)`: toonsoort, de tonen van S, A, T, B (zonder «SATB»), tussen haakjes de laddergraden; twee spaties ertussen. Alleen de melodie bekend: `F Dur:  A  (mi)`. Geen woord «Inzet». |
| Tekens | Gewone ASCII-tekens: `Bb`, `F#` (ook `bti`, `#fa`), en `-` als koppelteken. Toonsoort in het Duits: `F Dur`, mineur met kleine letter `f moll`. Lettertype in de PDF: `static/fonts/inzet-dejavu.ttf`. Zo ook in het venster (§2.4). |
| Download volgt toonhoogte | Staat bij een stuk een verschoven toonhoogte (algemeen of alleen dit stuk), dan overschrijft de browser bij de downloadknop van de pagina die inzetregel: verschoven namen en toonsoort, octaven zoals genoteerd (zonder vermelding van de verschuiving). De PDF-bouw merkt elke regel met een verborgen annotatie (`bibinzet {id,x,y,b}`). Zonder verschuiving of bij een fout (dan met melding) blijft de PDF zoals gebouwd. Vraagt CORS op de PDF-opslag. Code: `static/js/inzet-pdf.js`; lettertype `static/fonts/inzet-dejavu.ttf` (deel van DejaVu Sans). |
| Keuze Inzetregel | Heeft de pagina een stuk in VSA-notatie en een blad-PDF, dan staat naast het download-icoon de knop **Inzetregel** (blauw = met, grijs = zonder). De standaard komt uit de frontmatter van de pagina-`index.md`: `pdf_inzetregel: true` of `false`; zonder dat veld `true`. Een andere waarde is een bouwfout. Een afwijkende keuze onthoudt de browser per pagina (`localStorage` `bibliotheek-inzetregel`). Zonder regel dekt de browser bij de download elke gemerkte regel wit af (de witruimte blijft; de tekst zit nog onder het wit). Het gebouwde bestand bevat de regel altijd. |
| Op het scherm | Staat **Inzetregel** aan, dan staat dezelfde regel (toonhoogte zoals in de download) bij elk stuk dat hem op het blad heeft: op de hoogte van de knop **Inzet**, rechts ervan; past dat niet, dan eronder. Niet in partituurweergave en niet in print. Zonder knop Inzetregel op de pagina geen regel. |
| Octaaftekens | `+` of `-` achter notennaam én laddergraad: een octaaf boven of onder het do-octaaf (van do tot en met ti); twee octaven: `++`, `--`. Do-octaaf: bij vier stemmen vanaf do in het octaaf van de centrale C (C4–B4); bij alleen melodie vanaf de `do` van de `.vsa`. Kent de tooling het octaaf nog niet, dan geen teken. |
| Toonsoort | Vooraan, vóór de notennamen (zo is de `F` van `F majeur` geen stemhoogte), uit dezelfde bron als de noten (`vsa.beginnoten`, VSA-tooling from-ir.md §Beginnoten). Kent de tooling die nog niet, dan blijft de toonsoort weg. |
| Wanneer | Alleen als de bron op het blad een `.vsa` is (ook bij de weergavekeuze en translit). Niet bij partituur, `@sectie`, inline `::: vsa` of tekstblad. |
| Noten | Voor VSA-stukken dezelfde bronkeuze als de knop **Inzet** (§2.4), berekend door VSA-tooling `vsa.beginnoten` ([from-ir §Beginnoten](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/from-ir.md)). |
| Toonhoogte | Zoals genoteerd; de instellingen van de koorleider op het scherm (ook TB octaaf hoger) tellen niet. |
| Plaats | Op dezelfde bladzijde als het eerste systeem van het stuk. |
| Ontbreekt | Kent de gebruikte VSA-tooling `vsa.beginnoten` niet, of zijn er geen beginnoten: geen regel, wel een waarschuwing bij het eerste geval. |

Implementatie: `scripts/inzet_regel.py` en `scripts/index_md_pdf.py`; test:
`scripts/test_inzet_regel.py`.

### 2.6 Popups (uitleg en keuzemenu's)

| Onderwerp | Regel |
|---|---|
| Bovenop | De knop met een zichtbare popup komt boven alle andere knoppen en de paginakop (verhoog de laag van de knop, niet alleen van het paneel). Onder de muis wint van een open menu. |
| Uitleg bij hover | Alleen zolang de muis erop staat, of bij toetsenbordfocus (`:focus-visible`), niet op focus na een muisklik. Grote uitleg verschijnt na 0,4 s. |
| Klik en Escape | Daarna is de uitleg weg tot de muis of focus opnieuw komt. Escape sluit ook de menu's. |
| Keuzemenu | Het ♪-/`{}`-menu klapt dicht na een keuze en bij een klik erbuiten. |
| Aanraakscherm | Geen hover-uitleg. |

Nieuwe popups volgen deze regels (`static/css/site.css` blok «Popups», `static/js/site-nav.js`).

---

## 3. Titels en pagina-chrome (site)

| Context                 | Eis                                                                                                                                                                                                                                                                                                                                                                                                    |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Catalogusblad           | Precies **één** zichtbare hoofdtitel (template-H1 uit afgeleide catalogustitel). Geen tweede dezelfde titel via `bieb titel` of een Markdown-`#` met dezelfde tekst.                                                                                                                                                                                                                                   |
| Koormap-slot            | **Geen** template-H1. Bladtitel en rubrieken via `kop` (of afgesproken Markdown). Geen dubbele titel naast `bieb titel`.                                                                                                                                                                                                                                                                               |
| In de partituurtekening | Geen titel/ondertitel/componist/lyricist/credits — alleen muziek (**OSMD én SVG**, besluit 1). Catalogus-PDF-op-scherm mag wel een titel in het PDF-blad hebben (nood-fallback = printlook).                                                                                                                                                                                                           |
| Download/Print          | Nav **download-icoon** volgt translit-knoppen (`index.md.pdf` of `index.md.translit-*.pdf`). Per muziekblok: ♪-menu oefenen/beluisteren (beide weergaven als die er zijn); knop VSA/Partituur bij twee weergaven; catalogus **{}** ook Bronnen + SVG/OSMG. **Oefenen** wisselt Coria-URL mee met translit (gewoon `.mxl` ↔ `…translit.mxl`). Geen score-Download naar product-PDF. |

---

## 4. Gedeeld schermpakket (OSMD én SVG)

Bindend voor elke partituurtekening op het scherm, ongeacht of de site OSMD
of SVG toont. Implementatie: OSMD in `static/js/score-osmd.js`; SVG via
VSA-tooling-export. Gaps aan de SVG-kant → ticket/PR in VSA-tooling, geen
stille versoepeling van deze regels in de site.

### 4.1 Chrome in de partituurtekening

| Onderdeel                                                    | Op het scherm                                                                                                       |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Partituurtitel / ondertitel / componist / lyricist / credits | Uit (besluit 1)                                                                                                     |
| Partijnamen en partijafkortingen                             | Uit (besluit 4)                                                                                                     |
| Metronoomtekens                                              | Uit (besluit 4)                                                                                                     |
| Maatsoort (o.a. vaste 4/4)                                   | Uit — senza misura; geen valse 4/4 (besluit 4)                                                                      |
| Maatnummers                                                  | Aan op **beide** ketens. Voorkeur: begin van elk systeem. Minimaal: minstens één maatnummer per systeem (besluit 3) |
| Lettertype (tekst/cues/lyrics-stijl)                         | Source Sans 3 op **beide** ketens (besluit 5)                                                                       |

### 4.2 Cues (liturgische aanwijzingen boven de noten)

Doel blijft besluit 6: dezelfde wrap-/centreer-look op beide ketens. **Nu**
zijn enkele regels alleen bindend voor OSMD; MuseScore-SVG (`mvsa svg` /
layout `muziek`) is daar best-effort — zie de tijdelijke uitzondering
onderaan deze paragraaf.

| Eis                                 | Keten              | Toelichting                                                                                                                                             |
| ----------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Juiste maat                         | Beide              | Cue hoort bij de maat van de eerste noot van die aanwijzing.                                                                                            |
| Niet over maatstrepen / wrap        | Beide              | Cue-tekst blijft binnen de maat; bij noodzaak wrap naar twee regels (`t1` / `… t2`-achtig; MuseScore-SVG: wrap op `...`).                               |
| Breedte / inklappen naar één regel  | **OSMD-only** (nu) | Eerst ruimte voor twee regels; inklappen naar **één** regel alleen als die ene regel nog past (`score-osmd.js`). MuseScore-SVG doet dat inklappen niet. |
| Inklappen: onderste hoogte          | **OSMD-only** (nu) | Bij inklappen: onderste regel houden; één-regelcues op die onderste hoogte.                                                                             |
| Na centreren: cues niet meeschuiven | **OSMD-only** (nu) | Cues blijven op de (oude) eerste-noot-positie; niet meeschuiven met de noten. Op MuseScore-SVG geen gelijk mechanisme.                                  |

**Tijdelijke uitzondering (MuseScore-SVG):** zolang scherm-SVG via
**MuseScore** (`mvsa svg` / layout `muziek`) wordt gegenereerd, zijn de
rijen hierboven gemarkeerd **OSMD-only** een bewuste keten-uitzondering —
niet geschrapt uit de norm. **Zodra** MuseScore niet meer de
SVG-generator voor het scherm is, gelden die regels weer **voor beide**
ketens (zelfde informatiedichtheid én dezelfde cue-/centreer-look), tenzij
een nieuw productbesluit anders zegt. Versoepel ze niet stilzwijgend als
«voor altijd open».

### 4.3 Noten, lyrics, afstand

| Eis                          | Keten              | Toelichting                                                                                                                                                                                                                      |
| ---------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Centreren in maatbreedte     | **OSMD-only** (nu) | Noten (en bijbehorende lyrics/dashes) centreren in de beschikbare maatbreedte wanneer er genoeg wit links én rechts is. MuseScore-SVG: alleen `measureSpacing`, geen OSMD-centreer.                                              |
| Korte stukken                | Beide              | Geen nutteloos uitgerekte lege maten; cues en tekst blijven leesbaar.                                                                                                                                                            |
| Lange stukken                | Beide              | Systeemovergangen blijven kloppen (ook KSL); horizontale scroll alleen als de viewport echt te smal is. OSMD: past mee bij echte breedtewijziging (eigen resize-handler; geen OSMD-`autoResize`, anders knippert centreren weg). |
| Wit                          | Beide              | Tussen systemen en notenbalken genoeg ruimte zodat lyrics en cues niet in elkaar lopen.                                                                                                                                          |
| Lettergrepen over maatstreep | **OSMD-only** (nu) | Laatste lettergreep vóór een maatstreep en eerste erna blijven visueel gescheiden (geen «wordtte-»). OSMD: `LyricOverlapAllowedIntoNextMeasure` laag + lyric-x-padding in `score-osmd.js`.                                       |

Zelfde **informatiedichtheid** op beide ketens: noten, lyrics, cues,
speelplan-navigatie; geen chrome-ruis (besluit 7). Lange recite en
same-pitch melisma volgen de print-eindvorm (S8/S13) in from-ir MusicXML
zodat OSMD niet “één noot per lettergreep” meer toont waar het blad
collapse heeft — zie VSA-tooling [partituur-ir](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/partituur-ir.md).
Geen eis tot pixel-/engraving-gelijkheid buiten deze regels (besluit 2).
De OSMD-only-rijen in §4.2–4.3 vallen onder dezelfde tijdelijke uitzondering
als in §4.2 (weer beide ketens zodra scherm-SVG niet meer via MuseScore
loopt).

### 4.4 Speelplan-bladvorm (navigatie op het blad)

Wanneer de bron een `@speelplan` heeft, moeten **beide** generatoren de
bladvorm-navigatie kunnen tonen (herhaal, volta, D.S./D.C., Fine, Coda, …)
volgens de prioriteiten in
[speelplan.md](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/specification-mvsa/speelplan.md)
(compacte conventionele notatie; expand alleen als vangnet). Geen
blok-id-labels boven maten als navigatie genoeg is.

Kort overzicht (details en patronen blijven in speelplan.md):

| Prio | Patroon (voorbeeld)     | Bladtekens                      |        |             |
| ---- | ----------------------- | ------------------------------- |        |             |
| 1    | plan = blokvolgorde     | niets extra                     |        |             |
| 2    | `(a,b)×n+(a,c)`         | herhaal + volta                 |        |             |
| 3    | `prefix + X×n + suffix` | `\                              | : … :\ | ` (+ times) |
| 4    | D.S./D.C. al Fine       | Segno + Fine + sprong           |        |             |
| 5    | D.S./D.C. al Coda       | Segno / To Coda / Coda + sprong |        |             |
| 6    | rest                    | expand (uitgeschreven op blad)  |        |             |

**Acceptatie:**

1. **VSA-tooling** — from-ir MusicXML bevat dezelfde navigatiemarkeringen als
   partituur-MusicXML (bestaande tests daar).
2. **Bibliotheek** — handmatige of ad-hoc browsercontrole: OSMD moet die
   tekens **zichtbaar tekenen** (VexFlow-modifiers / SVG), niet alleen dat
   ze in `.from-ir.musicxml` staan (besluit 9). De aparte
   Playwright-steekproef is uit `check`/CI gehaald.

Repro-voorbeeld volta: catalogus
`alleluia/toon-1-kiev/groningen` (`@speelplan 1, 2, 1, 2, 1, 3`).

---

## 5. Keten-specifiek (levering, geen tweede lookwereld)

### 5.1 OSMD

| Eis       | Toelichting                                                                                                                                                                                                                                                                             |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bron      | Sibling `{stam}.mvsa.from-ir.musicxml`.                                                                                                                                                                                                                                                 |
| Gedrag    | Volgt §4; bron van waarheid voor clientgedrag: `static/js/score-osmd.js`.                                                                                                                                                                                                               |
| S8-recite | From-ir mag spacer-markering (`<notehead>none</notehead>`) blijven houden voor product/CI. Op het **scherm** beslist alleen de {}-stand SVG/OSMG — geen S8-bypass meer. Tooling: [osmd-s8-recite](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/osmd-s8-recite.md). |
| Systemen  | Volgens MusicXML (`newSystemFromXML`); cues niet afkappen.                                                                                                                                                                                                                              |

### 5.2 SVG (default-schermstand)

| Eis        | Toelichting                                                                                                                                                                                                                                                                                                                |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bron       | Sibling `{stam}.mvsa.svg` of `{stam}.vsa.svg` (preferred); legacy bladermap-SVG alleen zolang de sibling ontbreekt.                                                                                                                                                                                                        |
| Rol        | **Default** schermstand via {}-menu. Ook bruikbaar zonder from-ir (`.vsa`, basispartituur-`.mscz`).                                                                                                                                                                                                                        |
| Look       | Zelfde pakket als §4 (titel/chrome uit, Source Sans 3, maatnummers, cues, speelplan-nav). Export: VSA-tooling layout `muziek` / MuseScore 4. Cue-inklappen / cues-niet-meeschuiven / noten-centreren: nu **best-effort** t.o.v. OSMD (§4.2–4.3); weer verplicht voor beide zodra scherm-SVG niet meer via MuseScore loopt. |
| Kolom      | Breedte volgt de contentkolom; geen horizontale overflow buiten de kolom op oefenhoek-pagina’s (`overflow-x` begrensd).                                                                                                                                                                                                    |
| Site-titel | Het onderdeel `muziek` zet geen extra HTML-titel.                                                                                                                                                                                                                                                                          |

**Steekproef (chrome OK):** catalogus
`alleluia/toon-1-kiev/groningen` — `.mvsa.svg` zonder zichtbare
partituurtitel/componist, zonder valse 4/4 (`TimeSig`); wel maatnummers +
volta. Enige `<title>mvsa-…</title>` is SVG-meta, geen bladkop. Technische
gap-audit: VSA-tooling
[`docs/plans/schermeisen-vereniging.md`](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/schermeisen-vereniging.md).

**Steekproef (S8 / schermstand):** catalogus `alleluia/toon-8-kiev/groningen` —
default **SVG** toont sibling `.mvsa.svg`; via {} kun je **OSMG** (from-ir)
kiezen om te vergelijken. OSMD+adapter-doelbeeld blijft peilbaar met
`s8-alleluia-hide-check.mjs` op de S8-experimentbranch.

Als MuseScore een §4-regel die **wel** voor beide ketens bindend is nog
niet haalt: documenteer de gap of open een VSA-tooling-ticket — versoepel
de eis hier niet stilzwijgend. De tijdelijke OSMD-only-rijen (§4.2–4.3)
zijn géén vrijbrief om besluit 6 voor altijd af te zwakken.

---

## 6. Basispartituur-`.mscz` op het scherm

| Eis                    | Toelichting                                                                                                              |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Voorkeur keten         | Zelfde volgorde als §2: als er een canonieke `.mvsa` + from-ir is, wint OSMD; anders SVG; anders PDF van het mscz-spoor. |
| Alleen `.mscz` (+ PDF) | Scherm toont vaak de catalogus-PDF als blad — dat is **nood-fallback**, niet de eindlook.                                |
| Titel                  | Geen tweede Hugo-titel; PDF mag wel eigen bladkop hebben. SVG van dit spoor volgt §4 zodra die export er is.             |

**Nog niet normatief:** wanneer elke mscz-UV Score-IR/OSMD móet hebben vóór
publicatie. Publicatiecontrole eist nu from-ir voor canonieke `.mvsa`, niet
voor elke losse `.mscz`.

---

## 7. Tekstblad (`.tekstblad.md`)

| Eis    | Toelichting                                                                                                                                                                                                |
| ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scherm | Body van sibling `{stam}.tekstblad.md` (HTML via `bieb-score`). Blokken `::: vsa-notatie` komen als SVG via `{stam}.tekstblad.scherm.html` (`products --kinds tekstblad`). Geen OSMD-/partituur-SVG-keten. |
| Inhoud | Leesbare liturgische tekst/dialoog, met inline VSA als getekende notatie.                                                                                                                                  |
| Titel  | Zelfde paginaregels als §3.                                                                                                                                                                                |
| Print  | Blad = `index.md.pdf` (nav) op de catalogus-leaf **én** op koormap-slots die via `bieb` naar dat tekstblad wijzen (`scripts\pdf.cmd`). Product-`.tekstblad.pdf` is geen schermviewer.                      |

---

## 8. Checklist voor steekproef / review

Per geopende catalogus- of koormap-URL:

1. Juiste keten (§2): zie je OSMD waar from-ir bestaat, anders SVG, anders tekstblad-md / PDF?
2. Titels (§3): geen dubbele hoofdtitel; geen titel/credits **in** de partituurtekening?
3. Chrome gedeeld (§4.1): geen partijnamen, metronoom, maatsoort; Source Sans 3; maatnummers (minstens één per systeem, bij voorkeur begin systeem) — **op OSMD én SVG**?
4. Cues / centreren / wit (§4.2–4.3): leesbaar, niet afgekapt, niet over maatstrepen? Op OSMD: inklappen / cues niet meeschuiven / noten centreren. Op MuseScore-SVG: wrap + juiste maat volstaan nu; centreer/inklappen is best-effort tot scherm-SVG niet meer via MuseScore loopt.
5. Speelplan (§4.4): bij bron met `@speelplan` — zichtbare herhaal/volta/D.S./… (niet alleen in het MusicXML-bestand)? Steekproef minstens `alleluia/toon-1-kiev/groningen`.
6. Kolom / fallback (§5–7): SVG/mscz/tekstblad zichtbaar in de kolom; geen extra site-titel door `muziek`?
7. Download: nav-pagina-PDF; tip-icoon **♪** (en op catalogus **{}**) werken?

8. Blad-PDF met streepjesnotatie (§2.3): tekens boven en onder de tekst, niet erdoorheen?

Neem in een steekproef **korte én lange** stukken mee (en bij mvsa bij voorkeur
ook een multi-`bieb`-pagina NL+KSL).

---

## 9. Wat dit document niet regelt

- CoriB (latere oefen-UI); **Oefenen** (♪) blijft externe `coria.nl`
- Inhoud/validiteit van VSA/MVSA-bronnen (validate / tooling)
- Layoutprofielen van MuseScore-print (`layout.cmd`, A4-PDF)
- Pixel-perfecte gelijkheid tussen SVG-fallback en OSMD (bewust niet verplicht)
- From-ir / speelplan-MusicXML-generatie (VSA-tooling)

**Niet meer «SVG open» (beide ketens):** Source Sans 3, cue-wrap op `...` /
juiste maat, chrome uit (titel/partijnamen/metronoom/maatsoort),
maatnummers — dat blijft §4 voor OSMD én MuseScore-SVG.

**Tijdelijk OSMD-only (niet «voor altijd open»):** cue-inklappen naar één
regel, cues niet meeschuiven na centreren, noten+lyrics centreren in de
maatbreedte — zie §4.2–4.3. Die regels blijven in de norm; MuseScore-SVG
mag ze nu missen. Zodra scherm-SVG niet meer via MuseScore loopt, gelden
ze weer voor beide ketens. Overige gaps: ticket/PR in VSA-tooling, geen
stille site-uitzondering.

Wijzigingen aan lookregels: PR op dit bestand; OSMD-gedrag in
`score-osmd.js` synchroon houden.

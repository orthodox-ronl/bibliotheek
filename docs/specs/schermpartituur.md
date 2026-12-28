# Schermpartituur (lookafspraken)

Normatief voor hoe **muziek op het scherm** eruit moet zien in de
bibliotheek-site (catalogusblad en koormap-slot via `bieb` / `muziek`).
Doel: beheerders en bouwers toetsen dezelfde checklist; QA vóór
`development` → `main` gebruikt dit document.

**Eén pakket voor beide schermgeneratoren:** de VSA-SVG naast de bron én de
**eigen muziekrenderer** van VSA-tooling (`mvsa svg --engine eigen`,
Score-IR → SVG) met de standen **Noten** en **Noten + VSA**, geschakeld via het
**{}**-menu (§2.1). MuseScore-SVG's (`.mvsa.svg`, `.mscz.svg`) worden niet meer
gemaakt (besluit 2026-12-11; de CI installeert geen MuseScore meer); alleen een handmatig print-blad staat nog op de site. Semantiek +
deze lookregels zijn bindend; pixel-perfecte gelijkheid tussen de ketens is
dat niet (besluit 2). De regels voor cues, maatverdeling en wit (§4.2–4.3)
zijn ontleend aan wat de muziekrenderer doet (O2, O3, O6, O7).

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
| Muziekrenderer (Score-IR → SVG) | [eigen-partituur-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/eigen-partituur-svg.md) · [score-ir](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/score-ir.md)    |
| Translit-SVG-knoppen      | [translit-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/translit-svg.md)                                                                                        |
| Leesbaarheid / R\* / S8   | [mscz-leesbaarheid](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/mscz-leesbaarheid.md) · checklists                                                                 |

Implementatie muziekrenderer: VSA-tooling [eigen-partituur-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/eigen-partituur-svg.md) (moet dit
document volgen); op de site maakt `scripts/build_scherm_svg.py` de plaatjes.
SVG-export (titel uit, Source Sans 3, cues, …): VSA-tooling-stap
`mvsa svg` / layout `muziek` — niet in deze repo.

Speelplan-syntax en prioriteiten: niet hier dupliceren; zie
[VSA-tooling — speelplan](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/specification-mvsa/speelplan.md).
Bladvorm op scherm: §4.4 hieronder.

---

## 1. Scherm versus print/download

| Kanaal                | Bedoeling                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Scherm**            | Doorlopende partituur om mee te lezen/oefenen in de browser. Geen A4-bladkaders als primaire look. Translit-icoonknoppen wisselen per schermstand naar het bijbehorende plaatje (§2.2).                                                                                                                                                                                                                                                                                             |
| **Download (pagina)** | Nav **download-icoon** (pijl omlaag): `index.md.pdf` (translit uit), of `index.md.translit-latn.pdf` / `index.md.translit-cyrl.pdf` (één knop), of `index.md.translit-beide.pdf` (beide knoppen; hybride UV → uit `.translit.svg`, anders per UV de enkelvoudige sibling). Geen score-knoppen naar product-`.vsa.pdf` / `.mvsa.pdf`. Hosting: lokaal in de build als aanwezig, anders R2 `development/` (override) of `production/` — [pdf-r2.md](../plans/pdf-r2.md). Welke translit-PDF’s het icoon kent, volgt uit de translit-SVG’s van de stukken op de pagina, niet uit lokale PDF-bestanden. Het icoon volgt ook de schermstand (§2.2, *Blad-PDF per stand*). |

**Gebreken-markering (bibliotheek-laag):** als de *effectieve* markering
aan staat (`gebreken: true` op leaf, variant-`_index` of
zangstuk-`_index`, met overerving; dichtstbijzijnde expliciete waarde
wint), toont het scherm een rode banner met de vaste tekst «Gebreken -
niet als definitief gebruiken»; `index.md.pdf` (en translit-PDF’s)
krijgen een watermark; sibling-SVG’s krijgen na `products` een
stempelgroep (`id="bibliotheek-gebreken-stempel"`). Dat is **geen**
wijziging van het VSA-tooling-contract voor kale muziek-SVG — alleen een
consumer-nabewerking. Handleiding:
[Status en check](../../content-source/handleiding/publiceren/status-en-check.md).

Op het scherm forceert het onderdeel `muziek` **geen** paginatitel. Titels
horen bij de Hugo-pagina (catalogus-H1) of bij koormap-`kop` / Markdown.

---

## 2. Welk plaatje op het scherm

### 2.1 Standen: VSA, Noten, Noten + VSA

Een muziekstuk heeft hooguit drie **standen**. Er staan geen
MuseScore-plaatjes op de site (scherm en blad-PDF), met één uitzondering: een
handmatig print-blad (`*.print.*`, §2.2).

| Stand           | Op scherm en op de blad-PDF                                                                     |
| --------------- | ------------------------------------------------------------------------------------------------ |
| **VSA**         | `{stam}.vsa.svg` of `{stam}.mvsa.vsa.svg` (streepjesnotatie), of het handmatige print-blad; plus translit-siblings |
| **Noten**       | eigen muziekrenderer, alleen de noten (§2.2)                                                     |
| **Noten + VSA** | eigen muziekrenderer, noten met VSA (§2.2)                                                        |

VSA staat voor Vereenvoudigde Slavische Accentnotatie. Een stuk heeft de stand
VSA als er een VSA-plaatje (of print-blad) is, en Noten / Noten + VSA als de
eigen renderer het stuk kan tekenen (§2.2). Bij een `.vsa` met een
`.vsa.mvsa` (troparen, kondaken, stichiren uit een template) komt de VSA uit de
`.vsa` en komen Noten / Noten + VSA uit de `.vsa.mvsa`.

**Waarmee een stuk opent**, in deze volgorde:

1. `weergave="…"` op `bieb` / `muziek` (koormap);
2. frontmatter `weergave: …` in de blad-`index.md` van de uitvoeringsvorm
   (niet bij een `@sectie`);
3. VSA als het stuk die stand heeft, anders Noten.

`weergave` is `vsa` (VSA), `partituur` (Noten), `noten-vsa` (Noten + VSA) of
`musescore` (oude waarde; opent nu als Noten). Iets anders is een bouwfout.
Vraagt een plek uitdrukkelijk `vsa` terwijl het stuk alleen Noten heeft, dan is
dat ook een bouwfout (`fix` maakt de VSA-weergave op verzoek, §2.1a). Vraagt
een plek Noten terwijl er (nog) geen plaatje van de renderer is, dan geeft Hugo
een waarschuwing en opent het stuk in VSA.

**Kiezen** gaat in het menu **{}** (§2.2), op catalogus én koormap. Het menu
toont alleen de standen die het stuk heeft, en alleen als er iets te kiezen
is. Een keuze geldt voor de **hele pagina**: elk stuk dat die stand heeft gaat
erin; een stuk zonder die stand blijft in de stand waarin het opende. Niets
wordt onthouden (niet na herladen, niet op andere pagina's). Er zijn geen
losse knoppen *VSA | Partituur* meer.

Implementatie: `layouts/partials/bieb-score.html` (root `data-scherm-root`
met `data-stand-open` en `data-standen`), `layouts/partials/score-noten-bron.html`,
`static/js/score-schermstand.js`. De blad-PDF volgt dezelfde regel in
`scripts/index_md_pdf.py` (`standen`, `tekenstand`); houd ze gelijk.

**Download volgt de stand.** De pagina-download (nav-pijl) wijst naar de PDF
die bij de gekozen stand past:

| Keuze         | Bestand                          |
| ------------- | -------------------------------- |
| niets gekozen | `index.md.pdf`: elk stuk zoals het opent |
| VSA           | `index.md.weergave-vsa.pdf`      |
| Noten         | `index.md.weergave-noten.pdf`    |
| Noten + VSA   | `index.md.weergave-vsanoten.pdf` |

Plus `….translit-latn|cyrl|beide.pdf` waar de standaard die ook heeft. In zo'n
PDF staat elk stuk in de gekozen stand als het die heeft, anders zoals het
opent. Een stand krijgt alleen een eigen PDF als er op het blad een stuk is
dat die stand heeft **en** anders opent; anders is het `index.md.pdf`. Zo zijn
er per blad hooguit vier PDF's (plus translit). `pagina-acties.html` en
`index_md_pdf.blad_varianten` volgen die regel; `check` meldt een ontbrekende
of verouderde variant.

### 2.1a VSA-weergave op verzoek (stuk met alleen een `.mvsa`)

Een uitvoeringsvorm met een `.mvsa` en zonder eigen `.vsa` heeft standaard
alleen een partituur. Vraagt een pagina om streepjesnotatie, dan wordt die uit
de `.mvsa` gemaakt: `{stam}.mvsa.vsa`, met `.vsa.svg`, de translit-SVG's en
`.vsa.products-meta.json`. De `.mvsa` blijft de enige bron die iemand bewerkt.

**Vragen** is: `weergave="vsa"` of `schrift=` op `bieb` / `muziek`, of
`weergave: vsa` in de blad-`index.md` van de uitvoeringsvorm. Niet: de
standaardkeuze `vsa`, en niet een `@sectie`. Pagina's onder `input` en
`handleiding` tellen niet mee.

Vaste grenzen:

1. **Alleen op de plek die vraagt.** Elders (ook op de catalogusbladzijde)
   verandert er niets: geen extra knop, bron of download.
2. **Geen keten.** Uit `{stam}.mvsa.vsa` komen alleen plaatjes; geen mxl,
   audio, lyrics, zoektekst of mvsa.
3. **Opruimen.** Vraagt geen pagina er meer om, dan verwijdert `fix` de
   bestanden. In CI houdt een overgebleven bestand de publicatie niet tegen;
   een gevraagd maar ontbrekend bestand wel.

Maken: `fix` / `products`; `pdf.cmd` en `serve.cmd` maken zelf wat ontbreekt.
Code: `scripts/vsa_op_verzoek.py` (enige plek die bepaalt of er gevraagd
wordt), spoor `mvsa` in `scripts/plan.py`; regressie:
`scripts/test_vsa_op_verzoek.py`.

### 2.2 Tekenketen: eigen muziekrenderer (Noten, Noten + VSA)

**Noten** en **Noten + VSA** tekent de eigen muziekrenderer (VSA-tooling),
zonder MuseScore. Welke bron hij tekent (zelfde regel in
`layouts/partials/score-noten-bron.html`, `scripts/build_scherm_svg.py` en
`scripts/pdf_eigen.py` `noten_bron`):

1. een `.mvsa` (ook bij een `@sectie`);
2. anders een `.vsa.mvsa`;
3. anders een import-`.mscz.mvsa` (plaatje heet `{stam}.mscz.eigen-…`);
4. anders de `.vsa` zelf, eenstemmig.

Een map met een `*.print.*`-bestand tekent hij nooit. Een eenstemmige `.vsa`
krijgt één balk; elke bronregel een maat, korte maten samen op één regel;
`refrein` en strofenummers boven de balk. Zo'n partituur volgt de gewone regels
voor eenstemmige zangmuziek: stokken naar de middelste lijn, melismabogen aan
de kant van de noten, en een balk alleen tussen noten op één lettergreep
(andere achtsten krijgen een vlaggetje); zie VSA-tooling `eigen-partituur-svg`
O35/O36, O38 en O40.

Op **catalogus**-bladen staat in **{}** één platte lijst gewone knoppen: per
bronbestand *Bron (mvsa)* of *Bron (vsa)* (brontekst, die onder de knoppenrij
begint en het hele bestand toont), daarna de standen van het stuk: *VSA*,
*Noten*, *Noten + VSA* (§2.1). De getoonde stand heeft een groene achtergrond
(`aria-pressed`); elke keuze sluit de brontekst. Downloaden en printen zitten
niet in dit menu. Op **koormap** staat **{}** ook (dezelfde standen), maar
zonder Bronnen-lijst; heeft een stuk maar één stand, dan staat er geen {}.
Het ♪-menu is ook een platte lijst: *Oefenen* (Coria), en *Beluister* (één
audiobron) of *Beluister (melodie)* en *Beluister (meerstemmig)* (beide). Geen
koppen, hints of hover-submenu, dus ook op een tablet bruikbaar.

| Stand           | Bron op scherm |
| --------------- | -------------- |
| **VSA**         | `{stam}.vsa.svg` / `{stam}.mvsa.vsa.svg`, anders legacy bladermap-SVG, of het handmatige `….print.mscz.svg`. Met actieve translit-knop: bijbehorende `.translit-*.svg`. |
| **Noten**       | Muziekrenderer, beeld `notes`: `static/scherm/<pad>/{naam}.eigen-notes.svg`. Bouwresultaat (niet in git): `scripts/build_scherm_svg.py` (ook in `serve.cmd` en de Pages-build). |
| **Noten + VSA** | Muziekrenderer, beeld `vsa-notes`: `…eigen-vsa-notes.svg`, zelfde herkomst. |

De plaatjes voor *Noten* en *Noten + VSA* volgen de translit-knoppen: per stuk
bestaan `….eigen-notes.translit-latn|cyrl|beide.svg` (en idem `vsa-notes`),
gemaakt voor dezelfde schriften als de translit-SVG's. Ontbreekt een schrift
voor een stuk, dan toont het blok het gewone plaatje.

**Print-bronnen (`*.print.*`) zijn handmatig werk**: de build tekent daar
nooit iets van en maakt geen translit-plaatjes. Het handmatige
`….print.mscz.svg` is de stand VSA van dat stuk (de enige stand), blijft bij
elke keuze en elke translit-knop zichtbaar, en staat zo ook op de blad-PDF.
Voorbeeld: kleine-intocht `zo-wk-mg` (drie tekstregels in één systeem; later
misschien in `.mvsa`). Bij een blad met meer plaatjes (bijv. `.vsa.svg` mét
translit en `.print.mscz.svg` zonder) toont elke translit-stand per plaatje het
translit-zusje als dat bestaat, anders het gewone plaatje.

Een stuk waarvoor de muziekrenderer een fout geeft, krijgt een waarschuwing bij
het bouwen; op de blad-PDF staat dan de VSA-notatie (of het bestaande plaatje).

**Blad-PDF.** Zie §2.1 voor de bestanden per stand. Een stuk met `schrift=`
ziet er in elke stand hetzelfde uit (alleen VSA). Op papier is de regelbreedte
van de renderer iets smaller dan op het scherm (grotere letters); binnen
`pdf-bijelkaar` kiest `pdf.cmd` de regelbreedte met de grootste letters
([koormap-paginataal](koormap-paginataal.md) §9).
Code: `scripts/pdf_eigen.py` en `scripts/index_md_pdf.py`.

**Translit** (nav: icoonknoppen **Ксл→Latn** en **Nls→Кирл**,
onafhankelijk; default beide uit):
sitebreed in `localStorage` (waarden en bestandsnamen: `latn` =
Latijns schrift, `cyrl` = Cyrillisch schrift). Bouwen: `products --kinds vsa` /
`mvsa` + `pdf.cmd`. (``.mscz`` als notatiebron krijgt via
bibliotheek-products **geen** translit-SVG-siblings.)

**Richting niet beschikbaar.** Een knop is alleen aan te zetten als minstens
één stuk op de pagina in die richting een translit-plaatje heeft (dezelfde
telling als voor de translit-PDF's). Anders staat de knop doorgekruist, met
een stippelrand en de reden in de uitleg (op een aanraakscherm: tik). Zijn
beide richtingen niet beschikbaar, dan staat er één doorgekruiste knop
**Translit**; bij een handgemaakt blad of een vast schrift
(`schrift=`) noemt de uitleg dat. De bewaarde keuze
van de bezoeker blijft behouden en geldt weer op een pagina waar de richting
wel bestaat. Regressie: `tests/ui/test_transliteratie.py`.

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
tekening tot stand komt.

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
| Knop | **Inzet** met daarnaast het instelknopje (**±**, of de verschuiving), direct rechts van **♪**, catalogus en koormap. Niet in print. |
| Vier stemmen | Als het stuk een `….from-ir.musicxml` heeft (bij `@sectie`: die van de sectie). Eerste klinkende noot per stem: deel 1 `voice` 1 = S, `voice` 2 = A; deel 2 `voice` 1 = T, `voice` 2 = B. Rusten tellen niet. |
| Alleen melodie | Alleen `.vsa` en geen from-ir: knop **Inzet 1 stem**, het paneel zegt dat alleen de melodie bekend is, en er klinkt één toon. De noot komt uit `data/inzet-melodie.json` (`scripts/build_inzet_melodie.py`, rekent met VSA-tooling; niet in git). |
| Geen knop | Stuk zonder from-ir en zonder `.vsa` (bijv. alleen `.print.mscz` met handmatige PDF). |
| Klank | Volgorde S, A, T, B; elke toon standaard 0,5 s, 0,1 s stilte ertussen; A4 = 440 Hz. |
| Keuzes | Per regime (zie hieronder): **Toonhoogte** (per halve toon, hoogstens 12), **TB octaaf hoger** (standaard **aan**; alleen vierstemmig), **Volume** (Zeer zacht · Zacht · **Normaal** · Hard · Zeer hard; factor op de sterkte, nooit boven 1; het volume van het apparaat blijft de grens), **Toonlengte** (0,3 · **0,5** · 0,8 · 1,2 · 2 s) en **Klank** (**Orgel**, Fluit, Stemfluit door de browser gemaakt; Piano, Elektrische piano, Klavecimbel, Vibrafoon als opnamen). |
| Opnamen | `static/inzet-klanken/<map>/<midi>.mp3` met per map `LICENSE.txt` (herkomst, bewerking). Alleen de nodige bestanden van de gekozen klank worden opgehaald. Dichtstbijzijnde opname, afspeelsnelheid gecorrigeerd met de gemeten afwijking (`inzet-kern.js`). Laadt een opname niet, dan klinkt Orgel. Piano is CC BY 3.0: naamsvermelding in het paneel en op de startpagina; de andere zijn CC0. |
| Algemeen of dit stuk | Eén stel **algemene** keuzes voor alle stukken; een stuk (uitvoeringsvorm) kan **eigen** keuzes krijgen («Alleen voor dit stuk»). Wijzigen geldt voor wat bij dat stuk gekozen is. Eigen begint als kopie van algemeen; terug naar Algemeen wist de eigen keuzes. |
| Eigen zichtbaar | Knop oranje én het woord «eigen» erop. |
| Paneel | Van boven naar beneden: Algemeen / Alleen voor dit stuk, de inzetregel, TB octaaf hoger, dan onder elkaar Toonhoogte, Volume en Toonlengte, onderaan Klank. Trapsgewijze keuzes (Toonhoogte, Volume, Toonlengte) hebben dezelfde vorm: **−**, waarde, **+**, knoppen minstens 40 px hoog. Geen uitlegzinnen. Bij openen schuift de pagina zo nodig, zodat het paneel in beeld is. Sluit met Escape of een klik ernaast. |
| Inzetregel | Zelfde vorm als op de blad-PDF (§2.5), maar zoals het klinkt: met de gekozen toonhoogte en TB. Bijv. `F Dur:  A,F,C,F  (mi,do,so,do)`. |
| Onthouden | `localStorage` sleutel `bibliotheek-inzet` (`versie` 2): per apparaat en browser, niet gedeeld met het koor. Oudere opslag: toonhoogte, klank, lengte en volume blijven; TB krijgt de standaard. |
| Bediening | Nog eens klikken op **Inzet** stopt. Een andere **Inzet** of **Inzet** tijdens Beluisteren stopt wat al klinkt. |

In de oefenspeler staat dezelfde knop (met **±**) in de menubalk. Verschillen:
de beginnoten zijn die van de stemmen die je hoort (een gemute *andere* stem
valt weg, je eigen stem klinkt altijd), en de toonhoogte is die van
**Afspelen** (in het paneel geen knop Toonhoogte). Octaaf, volume, toonlengte
en klank zijn dezelfde keuzes als op de partituurpagina's.

Weergave (VSA/partituur), de schermstand en translit veranderen de inzet niet.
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
| Keuze Inzetregel | Kan bij een stuk op de pagina een inzet gegeven worden (1 stem of meer, met of zonder VSA, met of zonder blad-PDF), dan staat in de balk de knop **Inzetregel** (naast het download-icoon als dat er is) (blauw = met, grijs = zonder). De standaard komt uit de frontmatter van de pagina-`index.md`: `pdf_inzetregel: true` of `false`; zonder dat veld `false` (standaard uit). Een andere waarde is een bouwfout. Een afwijkende keuze onthoudt de browser per pagina (`localStorage` `bibliotheek-inzetregel`). Zonder regel dekt de browser bij de download elke gemerkte regel wit af (de witruimte blijft; de tekst zit nog onder het wit). Het bestand dat de site aanbiedt (gebouwd in CI) bevat de regel altijd; een lokaal gebouwde blad-PDF alleen met `pdf.cmd --inzetregel`. |
| Op het scherm | Staat **Inzetregel** aan, dan staat dezelfde regel (toonhoogte zoals in de download) bij elk stuk waarvoor een inzet te geven is (ook als de download of de VSA-weergave ontbreekt): op de hoogte van de knop **Inzet**, rechts ervan; past dat niet, dan eronder. Ook in partituurweergave (uitzetten kan met de knop Inzetregel); niet in print. Zonder knop Inzetregel op de pagina geen regel. |
| Octaaftekens | `+` of `-` achter notennaam én laddergraad: een octaaf boven of onder het do-octaaf (van do tot en met ti); twee octaven: `++`, `--`. Do-octaaf: bij vier stemmen vanaf do in het octaaf van de centrale C (C4–B4); bij alleen melodie vanaf de `do` van de `.vsa`. Kent de tooling het octaaf nog niet, dan geen teken. |
| Toonsoort | Vooraan, vóór de notennamen (zo is de `F` van `F majeur` geen stemhoogte), uit dezelfde bron als de noten (`vsa.beginnoten`, VSA-tooling from-ir.md §Beginnoten). Kent de tooling die nog niet, dan blijft de toonsoort weg. |
| Wanneer | Alleen als de bron op het blad een `.vsa` is (ook bij de weergavekeuze en translit). Niet bij partituur (ook niet een `.vsa` in de stand Noten of Noten + VSA), `@sectie`, inline `::: vsa` of tekstblad. |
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
| In de partituurtekening | Geen titel/ondertitel/componist/lyricist/credits — alleen muziek (**muziekrenderer én SVG**, besluit 1). Catalogus-PDF-op-scherm mag wel een titel in het PDF-blad hebben (nood-fallback = printlook).                                                                                                                                                                                                           |
| Download/Print          | Nav **download-icoon** volgt translit-knoppen (`index.md.pdf` of `index.md.translit-*.pdf`). Volgt ook de schermstand (§2.1). Per muziekblok: ♪-menu oefenen/beluisteren; **{}** met de standen van het stuk (VSA / Noten / Noten + VSA), in de catalogus ook Bronnen. **Oefenen** wisselt Coria-URL mee met translit (gewoon `.mxl` ↔ `…translit.mxl`). Geen score-Download naar product-PDF. |

---

## 4. Gedeeld schermpakket (muziekrenderer én standaard SVG)

Bindend voor elke partituurtekening op het scherm, ongeacht of de site de
muziekrenderer of de standaard SVG toont. Implementatie: beide via VSA-tooling-export. Gaps aan de SVG-kant → ticket/PR in VSA-tooling, geen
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

Doel blijft besluit 6: dezelfde leesbare cue-look op beide ketens. De
muziekrenderer is hier leidend (O7 in
[eigen-partituur-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/eigen-partituur-svg.md));
de standaard SVG (MuseScore) volgt waar dat kan.

| Eis                          | Keten | Toelichting |
| ---------------------------- | ----- | ----------- |
| Juiste maat                  | Beide | Cue hoort bij de maat van de eerste noot van die aanwijzing. |
| Niet over maatstrepen / wrap | Beide | Cue-tekst blijft binnen de maat; bij noodzaak wrap naar twee regels (muziekrenderer: O7; MuseScore-SVG: wrap op `...`). |
| Inklappen naar één regel     | Muziekrenderer | Een cue van meer regels wordt één regel als die in de maat past; anders twee regels (O7a). MuseScore-SVG doet dat niet. |
| Hoogte                       | Beide | Onderste regel op de denkbeeldige 6e balklijn (O7). |

**Vervallen (stond hier als «OSMD-only»):** «cues niet meeschuiven na
centreren». De muziekrenderer heeft dat niet nodig: hij verdeelt breedte in
de maat zelf (O2) en zet de cue vast boven de balk (O7). Inklappen naar één
regel is wél behouden (O7a, 6 december 2026).

### 4.3 Noten, lyrics, afstand

| Eis                          | Keten              | Toelichting                                                                                                                                                                                                                      |
| ---------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Verdelen in maatbreedte      | Beide | Is een maat breder dan nodig, dan verdelen noten en bijbehorende lyrics de ruimte; niet links opeengepakt (muziekrenderer: O2; MuseScore-SVG: `measureSpacing`). |
| Korte stukken                | Beide              | Geen nutteloos uitgerekte lege maten; cues en tekst blijven leesbaar.                                                                                                                                                            |
| Lange stukken                | Beide              | Systeemovergangen blijven kloppen (ook KSL); horizontale scroll alleen als de viewport echt te smal is. De SVG schaalt mee met de kolombreedte. |
| Wit                          | Beide              | Tussen systemen en notenbalken genoeg ruimte zodat lyrics en cues niet in elkaar lopen.                                                                                                                                          |
| Lettergrepen over maatstreep | Beide | Tussen maatstreep en de laatste/eerste inkt blijft zichtbare witruimte (muziekrenderer: O3, O6), dus geen «wordtte-». |

Zelfde **informatiedichtheid** op beide ketens: noten, lyrics, cues,
speelplan-navigatie; geen chrome-ruis (besluit 7). Lange recite en
same-pitch melisma volgen de print-eindvorm (S8/S13) in from-ir MusicXML
zodat de tekening niet “één noot per lettergreep” meer toont waar het blad
collapse heeft — zie VSA-tooling [partituur-ir](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/partituur-ir.md).
Geen eis tot pixel-/engraving-gelijkheid buiten deze regels (besluit 2).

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
2. **Bibliotheek** — handmatige of ad-hoc browsercontrole: het scherm moet die
   tekens **zichtbaar tekenen** (SVG), niet alleen dat ze in de bron staan
   (besluit 9). De aparte
   Playwright-steekproef is uit `check`/CI gehaald.

Repro-voorbeeld volta: catalogus
`alleluia/toon-1-kiev/groningen` (`@speelplan 1, 2, 1, 2, 1, 3`).

---

## 5. Keten-specifiek (levering, geen tweede lookwereld)

### 5.1 Muziekrenderer (Noten, Noten + VSA)

| Eis       | Toelichting |
| --------- | ----------- |
| Bron      | Volgens §2.2 (`.mvsa`, `.vsa.mvsa`, import-`.mscz.mvsa`, `.vsa`) → `scripts/build_scherm_svg.py` → `static/scherm/<pad>/{naam}.eigen-notes.svg` en `.eigen-vsa-notes.svg` (ook per `@sectie`). Niet in git; herbouwd als bron of tooling veranderd is. |
| Gedrag    | Volgt §4; bron van waarheid: [eigen-partituur-svg](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/eigen-partituur-svg.md). |
| S8-recite | Eisen staan in eigen-partituur-svg (§ Recite (S8)) en worden door de muziekrenderer getest; op het **scherm** beslist alleen de {}-stand. |
| Lettertypen | Source Sans 3 en Edwin zitten ingebed in elke SVG (nodig omdat de SVG via `<img>` getoond wordt). |

### 5.2 MuseScore- en VSA-SVG

| Eis        | Toelichting                                                                                                                                                                                                                                                                                                                |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bron       | Sibling `{stam}.vsa.svg` (preferred); legacy bladermap-SVG alleen zolang de sibling ontbreekt. `{stam}.mvsa.svg` / `.mscz.svg` bestaan niet meer. |
| Rol        | De stand *VSA* (§2.1). Een handmatig print-blad (`….print.mscz.svg`) is de enige MuseScore-SVG op de site.                                                                                                                                                                                                                        |
| Look       | Zelfde pakket als §4 (titel/chrome uit, Source Sans 3, maatnummers, cues, speelplan-nav). Export: VSA-tooling layout `muziek` / MuseScore 4. Cues, maatverdeling en wit volgen §4.2–4.3. |
| Kolom      | Breedte volgt de contentkolom; geen horizontale overflow buiten de kolom op oefenhoek-pagina’s (`overflow-x` begrensd).                                                                                                                                                                                                    |
| Site-titel | Het onderdeel `muziek` zet geen extra HTML-titel.                                                                                                                                                                                                                                                                          |

**Steekproef (chrome OK):** catalogus
`alleluia/toon-1-kiev/groningen` — `.mvsa.svg` zonder zichtbare
partituurtitel/componist, zonder valse 4/4 (`TimeSig`); wel maatnummers +
volta. Enige `<title>mvsa-…</title>` is SVG-meta, geen bladkop. Technische
gap-audit: VSA-tooling
[`docs/plans/schermeisen-vereniging.md`](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/schermeisen-vereniging.md).

**Steekproef (S8 / schermstand):** catalogus `alleluia/toon-8-kiev/groningen` —
standaard **Noten** (muziekrenderer); via {} kun je **Noten + VSA** kiezen.
Om met MuseScore te vergelijken: `mvsa svg --engine musescore` (los gereedschap, geen product).

Als MuseScore een §4-regel die **wel** voor beide ketens bindend is nog
niet haalt: documenteer de gap of open een VSA-tooling-ticket — versoepel
de eis hier niet stilzwijgend.

---

## 6. Basispartituur-`.mscz` op het scherm

| Eis                    | Toelichting                                                                                                              |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Voorkeur keten         | Zelfde volgorde als §2: Noten uit de import-`.mscz.mvsa`; anders PDF van het mscz-spoor. Geen MuseScore-SVG op de site. |
| Alleen `.mscz` (+ PDF) | Scherm toont vaak de catalogus-PDF als blad — dat is **nood-fallback**, niet de eindlook.                                |
| Titel                  | Geen tweede Hugo-titel; PDF mag wel eigen bladkop hebben. SVG van dit spoor volgt §4 zodra die export er is.             |

**Nog niet normatief:** wanneer elke mscz-UV Score-IR móet hebben vóór
publicatie. Publicatiecontrole eist nu from-ir voor canonieke `.mvsa`, niet
voor elke losse `.mscz`.

---

## 7. Tekstblad (`.tekstblad.md`)

| Eis    | Toelichting                                                                                                                                                                                                |
| ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scherm | Body van sibling `{stam}.tekstblad.md` (HTML via `bieb-score`). Blokken `::: vsa-notatie` komen als SVG via `{stam}.tekstblad.scherm.html` (`products --kinds tekstblad`). Geen partituur-SVG-keten. |
| Inhoud | Leesbare liturgische tekst/dialoog, met inline VSA als getekende notatie.                                                                                                                                  |
| Titel  | Zelfde paginaregels als §3.                                                                                                                                                                                |
| Print  | Blad = `index.md.pdf` (nav) op de catalogus-leaf **én** op koormap-slots die via `bieb` naar dat tekstblad wijzen (`scripts\pdf.cmd`). Product-`.tekstblad.pdf` is geen schermviewer.                      |

---

## 8. Checklist voor steekproef / review

Per geopende catalogus- of koormap-URL:

1. Juiste keten (§2): zie je standaard SVG, anders tekstblad-md / PDF; zijn Noten en Noten + VSA kiesbaar waar de muziekrenderer een plaatje maakte?
2. Titels (§3): geen dubbele hoofdtitel; geen titel/credits **in** de partituurtekening?
3. Chrome gedeeld (§4.1): geen partijnamen, metronoom, maatsoort; Source Sans 3; maatnummers (minstens één per systeem, bij voorkeur begin systeem) — **op muziekrenderer én SVG**?
4. Cues / centreren / wit (§4.2–4.3): leesbaar, niet afgekapt, niet over maatstrepen? Cue op de 6e balklijn (lange cue in twee regels, korte in één), maten gelijkmatig verdeeld, wit rond maatstrepen.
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
- Pixel-perfecte gelijkheid tussen standaard SVG en muziekrenderer (bewust niet verplicht)
- From-ir (alleen nog bron voor de Inzet-knop) en speelplan-generatie (VSA-tooling)

**Niet meer «SVG open» (beide ketens):** Source Sans 3, cue-wrap op `...` /
juiste maat, chrome uit (titel/partijnamen/metronoom/maatsoort),
maatnummers — dat blijft §4 voor muziekrenderer én MuseScore-SVG.

Overige gaps: ticket/PR in VSA-tooling, geen stille site-uitzondering.

Wijzigingen aan lookregels: PR op dit bestand; muziekrenderer-gedrag in
VSA-tooling synchroon houden.

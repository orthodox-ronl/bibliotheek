---
title: "Koormap-blad schrijven"
linkTitle: "Koormap-blad"
weight: 26
---

# Koormap-blad schrijven

Op een **slot-pagina** (`index.md` onder `koormappen\…`) zet je zelf de
volgorde, de titels en de uitleg. Muziek haal je uit de catalogus met
`bieb`. Bladindeling voor het **download-icoon** (pagina-PDF) regel je
met `pdf-…`. Titels op het blad zet je met `kop` — geen HTML.

Lees eerst het model catalogus versus koormap in
[Catalogus en koormappen](../catalogus-en-koormappen/). Normatieve details:
`docs\specs\koormap-paginataal.md` in de repository (shortcodes en
paginacontract). Hoe de **partituur op het scherm** eruit moet zien
(muziekrenderer, SVG, titels): `docs\specs\schermpartituur.md`. Pagina-PDF bouwen:
[pdf](../../scripts/pdf/).

## Spiekbriefje

### De middelen

| Middel | Waarvoor |
| --- | --- |
| `bieb` | Muziek (en desgewenst titel of bron) uit de catalogus; met opties voor **weergave**, **schrift**, **uitlijning** en een **deel** van het stuk ([Opties op een muziekstuk](#opties-op-een-muziekstuk)) |
| `kop` | Bladtitel of rubriek (standaard: midden, groot) |
| `witruimte` | Extra ruimte tussen onderdelen (standaard: middel; ook `klein` / `groot`) |
| `pdf-bijelkaar` | In de download: dit blok bij voorkeur op **één** A4; met `tussenruimte` kun je de lege ruimte tussen stichen inkorten ([zie hieronder](#minder-witruimte-tussen-stichen)) |
| `pdf-pagina` | In de download: hier begint een **nieuw** A4-blad |

Op het web zie je geen bladscheiding door `pdf-pagina`; alles staat onder
elkaar. Alleen het **download-icoon** (en eventuele translit-PDF’s) gebruikt
die bladindeling, via `index.md.pdf` / `index.md.translit-*.pdf` naast de
Markdown.

### Muziek uit de catalogus

Alleen muziek (kort, met afsluitende `/>`):

```markdown
{{</* bieb id="ektinia/vrede/hemelum" /*/>}}
```

Zelfde uitvoeringsvorm, met titel en muziek (blokvorm — openen met `>`,
sluiten met `/bieb`; de korte vorm hierboven eindigt met `/>`):

```markdown
{{</* bieb id="ektinia/vrede/hemelum" */>}}
{{</* kop */>}}{{</* titel */>}}{{</* /kop */>}}
{{</* muziek */>}}
{{</* /bieb */>}}
```

Het id is altijd `zangstuk/variant/uitvoeringsvorm` (drie lagen, met
schuine strepen). Zonder onderdeelnaam betekent de korte `bieb` hetzelfde
als muziek. Binnen een `bieb`-blok mag je `muziek` en `titel` zonder
telkens het id te herhalen.

### Opties op een muziekstuk

Op `bieb` (korte vorm met `id`, of een openend `bieb`-blok) kun je opties
zetten die alleen voor **deze pagina** gelden. De catalogus verandert niet.
Bij een openend blok gelden ze voor alle `muziek` erin, tenzij die `muziek`
zelf een eigen waarde heeft.

| Optie | Waarden | Wat het doet | Standaard |
| --- | --- | --- | --- |
| `weergave` | `vsa`, `partituur`, `noten-vsa`, `musescore` | Waarmee het stuk opent | Wat in de `index.md` van het muziekstuk staat; anders VSA bij een `.vsa` en de noten bij een `.mvsa` |
| `schrift` | `latn`, `cyrl` | Zet de tekst van een `.vsa` of `.mvsa` vast in Latijns of Cyrillisch schrift ([welke bron kan](#vsa-of-ander-schrift-proberen)) | Niet vast: het stuk staat in zijn eigen schrift en de zanger kan zelf transliteren |
| `uitlijning` | `links`, `midden`, `rechts` | Plaats van een smal stuk (bijvoorbeeld een kort tropaar) op het blad | `links` |
| `regelbreedte` | getal van 200 tot 4000, bijvoorbeeld `1300` | Hoe breed een notenregel is **in de download (PDF)**: een grotere waarde = meer maten per regel, kleinere letters | `1150` (bij `pdf-bijelkaar` kiest het script zelf) |
| `systemen` | heel getal van 1 tot 12, bijvoorbeeld `2` | Het script zoekt zelf de regelbreedte waarbij dit stuk precies zoveel **systemen** (regels met noten) heeft, **in de download (PDF)** | Niet gevraagd |
| `id` met `@sectie` | `zangstuk/variant/uitvoeringsvorm@sectie-id` | Toont alleen die **sectie** van een `.mvsa`, bijvoorbeeld de openingsfrase | Het hele stuk |

#### Weergave: streepjesnotatie of partituur

Sommige muziekstukken hebben twee weergaven: VSA (Vereenvoudigde Slavische
Accentnotatie, de streepjesnotatie) en de partituur met notenbalken. Zonder
extra woord toont de koormap de weergave uit de `index.md` van het
muziekstuk. Staat daar niets, dan opent een stuk met een `.vsa` in VSA en een
stuk met een `.mvsa` in noten. Wil je op jouw koormap iets anders, zet het erbij:

```markdown
{{</* bieb id="tropaar/zondag-toon-4/hemelum" weergave="partituur" /*/>}}
```

| Je schrijft | De pagina opent met |
| ----------- | ------------------- |
| `weergave="vsa"` | VSA (streepjesnotatie) |
| `weergave="partituur"` | de partituur: **Noten** |
| `weergave="noten-vsa"` | de partituur: **Noten + VSA** |
| `weergave="musescore"` | oude waarde: de partituur, **Noten** |

Hetzelfde kan in de `index.md` van een muziekstuk, bovenin tussen de strepen
`---`, bijvoorbeeld `weergave: noten-vsa`.

De zanger kan op de website zelf wisselen in het menu **{}** bij de muziek:
**VSA**, **Noten** of **Noten + VSA** (alleen de standen die het stuk heeft).
Die keuze geldt voor de hele pagina; een stuk zonder die stand blijft zoals
het was. Het download-icoon volgt de keuze: `pdf.cmd` maakt daarvoor naast
`index.md.pdf` hooguit drie bestanden, `index.md.weergave-vsa.pdf`,
`index.md.weergave-noten.pdf` en `index.md.weergave-vsanoten.pdf`.
MuseScore-plaatjes staan niet meer op de site (behalve een handgemaakt
print-blad, zoals bij de kleine intocht `zo-wk-mg`).

De **inzetregel** (de beginnoten boven een stuk in VSA-notatie) staat in de
download van de site, maar niet in een PDF die je zelf maakt. Wil je hem toch,
gebruik dan `scripts\pdf.cmd <pad> --inzetregel`.

#### Schrift: Latijns of Cyrillisch

Een `.vsa` staat standaard in het schrift van de brontekst: Nederlands in
Latijns schrift, Kerkslavisch in Cyrillisch schrift. Wil je op **jouw
koormap-pagina** dezelfde tekst in het andere schrift, bijvoorbeeld een
Kerkslavisch stuk in Latijnse letters, of een Nederlandse tekst in
Cyrillisch, zet dan `schrift` erbij:

```markdown
{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" /*/>}}

{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" schrift="cyrl" /*/>}}
```

- `schrift="latn"` is Latijns schrift, `schrift="cyrl"` is Cyrillisch schrift.
- De transliteratie komt **op de plaats van** de brontekst. De pagina en de
  download (`index.md.pdf`) tonen dat stuk dus altijd in dat schrift.
- Wat al in dat schrift staat, blijft gelijk.
- Zo'n stuk reageert **niet** op de translit-knoppen **Ксл→Latn** en
  **Nls→Кирл** (zie hieronder), telt niet mee voor het tonen van die knoppen
  en kan niet naar partituur wisselen. Het kan met een `.vsa` of een `.mvsa`
  (zie [VSA of ander schrift proberen](#vsa-of-ander-schrift-proberen)).
- Een andere waarde dan `latn` of `cyrl`, `weergave="partituur"` erbij, een
  `@sectie`, of een stuk met alleen MuseScore (`.mscz`) geeft een foutmelding
  bij het bouwen.

Zet je `schrift` niet, dan kiest de **zanger** zelf (zie
[Wat de zanger zelf kan kiezen](#wat-de-zanger-zelf-kan-kiezen)). Gebruik
`schrift` alleen als dit stuk op deze pagina steeds in een vast schrift
moet staan.

#### VSA of ander schrift proberen

Wil je op jouw koormap streepjesnotatie, of de tekst in een ander schrift
(`schrift="cyrl"` of `schrift="latn"`), zet het bij de `bieb`-regel:

```markdown
{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" weergave="vsa" /*/>}}
{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" schrift="cyrl" /*/>}}
```

Of dat kan, hangt af van de bron van het muziekstuk:

| Bron in de catalogus | `weergave="vsa"` en `schrift=` |
| --- | --- |
| `.vsa` | Kan direct |
| `.mvsa` (zonder `.vsa`) | Kan; de streepjesnotatie wordt dan voor je gemaakt |
| alleen MuseScore (`.mscz`) | Kan niet |

Bij een `.mvsa` maken `pdf.cmd` en `serve.cmd` het ontbrekende plaatje zelf.
Voor je commit: draai `scripts\fix.cmd` en commit de nieuwe bestanden
(met `.mvsa.vsa` in de naam, in de catalogusmap) mee. Pas die bestanden nooit zelf aan;
wijzig de `.mvsa`. Haal je de regel weer weg, dan ruimt `fix` ze op.
De streepjesnotatie geeft één zangregel; kijk bij een rijk meerstemmig stuk
of het resultaat bruikbaar is.

#### Uitlijning

Een kort stuk (bijvoorbeeld een tropaar) is smaller dan de paginabreedte. Met
`uitlijning` bepaal je waar het staat, op de website en in de download:

```markdown
{{</* bieb id="kondak/johannes-de-barmhartige-toon-2/hemelum" uitlijning="midden" /*/>}}
```

Een stuk over de volle breedte verandert niet. Een andere waarde dan
`links`, `midden` of `rechts` geeft een foutmelding.

#### Oefenen bij een `::: vsa`-blok

Op de site staan onder elk `::: vsa`-blok de knoppen **Beluister** en
**Download .mxl**. Je hoeft daarvoor niets te doen: `serve` en de site maken de
bestanden zelf uit de tekst van het blok. Staan de knoppen er niet, kijk dan in
het venster van `serve` naar een regel die met `WAARSCHUWING` begint.

#### `::: vsa`-blok: uitlijning en regelbreedte

Achter `::: vsa` mag je op dezelfde regel `uitlijning` (`links`, `midden`,
`rechts`) en `regelbreedte` zetten. Een kleinere `regelbreedte` (standaard 800)
geeft een smaller plaatje met minder woorden per regel, op het scherm en in de
download:

```markdown
::: vsa uitlijning="midden" regelbreedte="500"
...de VSA-regels...
:::
```

#### Regelbreedte en aantal systemen (download)

Soms wil je dat een stuk in de download op precies twee regels (systemen) staat,
bijvoorbeeld de evangelielezing in het Nederlands én in het Kerkslavisch, ook
met transliteratie. Zet dan `systemen` erbij:

```markdown
{{</* bieb id="evangelielezing/default/hemelum" systemen="2" /*/>}}
{{</* bieb id="evangelielezing/default/hemelum-ksl" systemen="2" /*/>}}
```

Het script zoekt voor elke variant van de PDF (gewoon, Latijns, Cyrillisch,
beide) de smalste regelbreedte waarbij het stuk precies zoveel systemen heeft;
smal betekent grotere letters. Wil je zelf de breedte bepalen, gebruik dan
`regelbreedte="1300"`. Beide samen op hetzelfde stuk kan niet.

Goed om te weten:
- Het geldt alleen voor de **download** en alleen voor de eigen weergave
  (Noten, Noten + VSA). Op het scherm bepaalt de bron de regels.
- Past het aantal systemen niet (bijvoorbeeld 1 bij een zeer lang stuk), dan
  krijg je een foutmelding met wat wel kan.
- Met `scripts\pdf.cmd <pad> --proef` zie je meteen hoe het uitpakt.
- Op een openend `bieb`-blok geldt de optie voor alle `muziek` erin, tenzij
  `muziek` een eigen waarde heeft.

#### Een deel van een stuk

Zet `@sectie-id` achter het id om alleen die sectie van een `.mvsa` te tonen:

```markdown
{{</* bieb id="zangstuk/variant/uitvoeringsvorm@sectie-id" /*/>}}
```

Alleen een `@sectie` uit de bron kan; een `@blok` van het speelplan kan niet.
`scripts\products.cmd --kinds mvsa` maakt de plaatjes voor zo'n sectie
alleen als er ergens zo'n verwijzing staat. Wat een sectie is: zie
[.mvsa naslag](../../mvsa/naslag/#sectie).

#### Titel, bron en colofon uit de catalogus

Naast de muziek kun je gegevens van hetzelfde stuk laten overnemen. Gebruik
daarvoor een openend `bieb`-blok; wat erin staat hoort bij dat stuk:

```markdown
{{</* bieb id="ektinia/vrede/hemelum" */>}}
{{</* kop */>}}{{</* titel */>}}{{</* /kop */>}}
{{</* muziek */>}}
{{</* bron */>}}
{{</* /bieb */>}}
```

| Onderdeel | Wat het toont |
| --- | --- |
| `titel` (of `title`) | De titel van de uitvoeringsvorm, als gewone tekst (past in een `kop`) |
| `muziek` | De muziek (VSA of partituur), met het tip-icoon **♪** voor oefenen en beluisteren |
| `bron` | Korte bronvermelding |
| `copyright` | Korte copyright- of licentieregel |
| `colofon` | Het volledige colofon (bron, copyright, kopieertoestemming, bibliotheek-id) |
| `veld "pad"` | Een willekeurig veld uit de frontmatter van het stuk, bijvoorbeeld `veld "bron.uitgangspunt"` |

Een korte `bieb id="..."` **binnen** zo'n blok verandert het blok niet: de
volgende onderdelen horen nog steeds bij het buitenste stuk.

### Wat de zanger zelf kan kiezen

Dit zet je niet in de pagina; het zit in de site. Het is goed om het te
weten, want je kunt het niet voor de zanger vastzetten (behalve `weergave` en
`schrift` hierboven):

| Knop | Waar | Wat het doet |
| --- | --- | --- |
| **Ксл→Latn** | Bovenaan, in de navigatie | Kerkslavisch in Latijns schrift tonen, om mee te lezen |
| **Nls→Кирл** | Bovenaan, in de navigatie | Nederlands in Cyrillisch schrift tonen |
| **VSA** / **Noten** / **Noten + VSA** | Het menu **{}** bij de muziek | Streepjesnotatie, of notenbalken van de eigen muziekrenderer, met of zonder streepjes; geldt voor de hele pagina |
| **Inzet** | Boven de muziek | De beginnoten klinken na elkaar |
| Download-icoon | Bovenaan | PDF van deze pagina, volgens de gekozen schrift- en weergavestand |

De twee translit-knoppen werken onafhankelijk; beide ingedrukt geeft beide
richtingen. Een stuk waarop jij `schrift="latn"` of `"cyrl"` hebt gezet,
doet daar niet aan mee. De bestandsnamen en de PDF per stand staan in
[Catalogus en koormappen](../catalogus-en-koormappen/).

### Kopjes op het blad

```markdown
{{</* kop */>}}(1a) Vredeslitanie{{</* /kop */>}}

{{</* kop links middel */>}}Toon 1{{</* /kop */>}}
```

Optioneel bijsturen — alleen deze woorden, hoogstens één uitlijning en één
grootte:

| Soort | Woorden |
| --- | --- |
| Uitlijning | `links` · `midden` · `rechts` |
| Grootte | `groot` · `middel` · `klein` |

Zonder knoppen is de standaard **midden** en **groot** (typische
bladtitel). Een rubriek tussen partituren (zoals «Toon 1») zet je meestal
met `links` en `middel`.

De titel uit de frontmatter van dezelfde `index.md` hoef je niet
over te typen. Zet de Hugo-shortcode `param` in de kop; de veldnaam is
`title`:

```markdown
{{</* kop */>}}{{</* param title */>}}{{</* /kop */>}}
```

Op de site vult Hugo dat veld in. Het **download-icoon** (`pdf` op die
`index.md`) doet hetzelfde. Bestaat het veld niet, dan stopt de PDF-bouw
met een fout.

Gebruik geen `<h1 style=…>` en geen class-namen zoals
`koormap-tussenkop`. Gewone Markdown-koppen (`#`, `##`) mag je gebruiken
voor uitlegtekst; voor de bladtitel en rubrieken tussen partituren: `kop`.

Voor een korte regel die moet opvallen, zoals «Eer aan de Vader ...», is er
`tussenregel`: vet en iets groter, maar kleiner dan een `##`-kopje.

```markdown
{{</* tussenregel */>}}Eer aan de Vader ...{{</* /tussenregel */>}}
```

**Wat de download van Markdown kent:** koppen (`#`, `##`, `###`), gewone tekst
(elke regel apart; een te lange regel breekt af) en `::: vsa`-blokken. Vet,
schuin, links, lijsten, tabellen, citaten en streeplijnen kent de download
**niet**: de tekens (`**`, `_`, `[..](..)`, `|`, `>`) komen letterlijk op het
blad. Op de site werken ze wel.

### Witruimte tussen onderdelen

Lege regels tussen shortcodes geven **geen** zichtbare ruimte. Zet expliciet:

```markdown
{{</* witruimte */>}}
{{</* witruimte groot */>}}
```

### Nederlands en Kerkslavisch op één slot

Gebruik per uitvoeringsvorm de **titel in de taal van de lyrics** (zoals
`@title` in de `.mvsa`), daarna de korte `bieb` (alleen muziek). Geen
extra tussenkoppen «Nederlands» / «Kerkslavisch». Voorbeeld:

```markdown
{{</* kop */>}}1e Kleine Ektinia{{</* /kop */>}}

{{</* bieb id="ektinia/eerste-kleine/hemelum" /*/>}}

{{</* witruimte groot */>}}

{{</* kop */>}}Малая ектения{{</* /kop */>}}

{{</* bieb id="ektinia/eerste-kleine/hemelum-ksl" /*/>}}
```

Korte `bieb` met `/>` volstaat als je geen titel/bron uit de catalogus
op de pagina hoeft te trekken. Bij **grote** stukken (bijv. cherubijnenhymne)
begint elke taal op een **nieuw** blad: `{{</* pdf-pagina */>}}` ertussen,
geen `pdf-bijelkaar`.

### Bladindeling in de download

Nederlands en Kerkslavisch op **één** blad:

```markdown
{{</* pdf-bijelkaar */>}}
{{</* kop */>}}(1a) Vredeslitanie{{</* /kop */>}}
{{</* bieb id="ektinia/vrede/hemelum" /*/>}}
{{</* bieb id="ektinia/vrede/hemelum-ksl" /*/>}}
{{</* /pdf-bijelkaar */>}}

#### Minder witruimte tussen stichen

Bij een stuk in VSA (bijvoorbeeld de eerste, tweede en derde dagelijkse
antifoon) staat tussen de stichen en rond het refrein een lege regel. Wil je
dat kleiner, zet dan `tussenruimte` op `pdf-bijelkaar`:

```markdown
{{</* pdf-bijelkaar tussenruimte="50%" */>}}
...
{{</* /pdf-bijelkaar */>}}
```

`100%` is zoals het was; `50%` laat de helft van die extra lege ruimte staan;
`0%` laat alleen de gewone regelafstand over. Doordat er minder hoogte nodig
is, kan alles groter op het blad. Het werkt alleen in de download, alleen
binnen `pdf-bijelkaar` en alleen voor stukken in VSA (`.vsa`); partituren
veranderen niet. Met `scripts\pdf.cmd <pad> --proef` zie je het resultaat.

```

Elk op een **eigen** blad: laat `pdf-bijelkaar` weg en zet
`{{</* pdf-pagina */>}}` tussen de twee `bieb`-regels.

Compositie met rubrieken (zoals alleluia-tonen):

```markdown
{{</* kop */>}}(9b) Alleluia{{</* /kop */>}}

{{</* pdf-bijelkaar */>}}
{{</* kop links middel */>}}Toon 1{{</* /kop */>}}
{{</* bieb id="alleluia/toon-1-kiev/groningen" /*/>}}
{{</* kop links middel */>}}Toon 2{{</* /kop */>}}
{{</* bieb id="alleluia/toon-2-kiev/groningen" /*/>}}
{{</* /pdf-bijelkaar */>}}
```

Na wijzigingen aan shortcodes of volgorde: draai
[pdf](../../scripts/pdf/) opnieuw voor die slot-pagina, anders
blijft de oude download staan.

### Inhoudsopgave als tabel

Gewone tabellen op de site krijgen een eigen scrollgebied met vaste kop. Voor
een inhoudsopgave van een koormap (een lijst met nummer en titel) is dat
onhandig. Zet de tabel dan tussen `table-plain`: de tabel staat op zijn
natuurlijke breedte, zonder eigen scrollbalk.

```markdown
{{</* table-plain */>}}

| Nr | Titel |
| ---: | :---- |
| 1 | [Vredeslitanie](01-vredeslitanie/) |
| 2 | [Zegen mijn ziel de Heer](02-eerste-antifoon/) |

{{</* /table-plain */>}}
```

Laat een lege regel staan tussen `table-plain` en de tabel.

### Niet gebruiken op een koormap-blad

| Oud of elders | Gebruik hier |
| --- | --- |
| `pagebreak`, `pagina`, `keep-together`, `print-only`, `web-only` | Verwijderd; gebruik `pdf-pagina` / `pdf-bijelkaar` |
| VSA-demo-directives zoals `:::include` | `bieb` |
| HTML voor titels (`<h1 style=…>`, class `koormap-tussenkop`) | `kop` |

## Een blad voor meer koormappen (proef)

Staat dezelfde pagina in meer koormappen, zet de inhoud dan een keer in
`content-source\bladen\<koor>\<naam>.md` (alleen een `title` bovenaan, geen
`kop` met nummer). In elke koormap-pagina blijft de titel met het nummer staan,
met daaronder:

```markdown
{{</* blad "hemelum/trisagion-slav" */>}}
```

Een wijziging in het blad komt daarna in alle koormappen die ernaar verwijzen,
op het scherm en in de download.

Je hoeft voor zo'n pagina ook geen eigen map te maken: een regel in de lijst
`onderdelen` bovenaan de `_index.md` van de koormap is genoeg.

```yaml
onderdelen:
  - map: 07d-dialoog-met-diaken
    volgorde: 74
    nummer: "7d"
    titel: "Dialoog met de Diaken"
    blad: hemelum/dialoog-met-diaken
    nummer_op_blad: true
```

Verander je de lijst terwijl de site draait, typ dan in een tweede venster
`python scripts\onderdelen.py`. De mappen die dan verschijnen zijn
werkbestanden: daarin wijzig je niets.

## Voorbeelden in de site

Proefslots die deze taal al gebruiken:

- [Vredeslitanie (zondag)](/koormappen/hemelum/liturgie-zondag/01-vredeslitanie/)
- [Eerste kleine litanie (zondag)](/koormappen/hemelum/liturgie-zondag/03-eerste-kleine-litanie/)
- [Alleluia (zondag)](/koormappen/hemelum/liturgie-zondag/09-prokimen-alleluia/)

{{< navbuttons "Catalogus en koormappen|/handleiding/start/catalogus-en-koormappen/" "pdf|/handleiding/scripts/pdf/" >}}

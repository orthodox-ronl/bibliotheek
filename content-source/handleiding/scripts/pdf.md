---
title: "pdf"
linkTitle: "pdf"
weight: 52
---

# NAME

`scripts\pdf.cmd` — PDF van een koormap- of cataloguspagina
samenstellen uit kale blad-SVG’s en Markdown-koppen (geen
catalogus-product-PDF’s plakken)

# SYNOPSIS

```cmd
scripts\pdf.cmd <pad\naar\index.md|map> [--force] [-y] [--verbose]
scripts\pdf.cmd --all-koormappen [--force] [-y] [--verbose]
scripts\pdf.cmd <pad\naar\index.md|map> --proef [--alle-weergaven] [--niet-openen]
```

# DESCRIPTION

Maakt de PDF achter het **download-icoon** in de navigatie: eerst altijd
`index.md.pdf` naast de Markdown van een bladermap-pagina (Hugo page
resource). Dat is de PDF van de **getoonde pagina** (koormap-slot of
catalogus-uitvoeringsvorm), niet hetzelfde als een losse
catalogus-product-PDF van één uitvoeringsvorm.

Zelfde run schrijft waar nodig ook translit-pagina-PDF’s (§5a), uit de
translit-SVG-siblings:

| Broninhoud op het blad | Extra bestanden naast `index.md.pdf` |
| ---------------------- | ------------------------------------ |
| Puur Nederlands        | `index.md.translit-cyrl.pdf`          |
| Puur kerkslavisch      | `index.md.translit-latn.pdf`          |
| Hybride (Nederlands + Kerkslavisch in één bron) | latn- én cyrl-PDF, plus `index.md.translit-beide.pdf` uit `.translit.svg` |

**VSA of partituur.** Heeft een stuk op het blad beide, dan maakt `pdf.cmd`
voor elke andere keuze ook `index.md.weergave-<letters>.pdf` (letters `v` /
`p`, één per wisselbaar stuk, van boven naar beneden). Het download-icoon
kiest vanzelf het juiste bestand. `check` eist deze bestanden ook. Grens: 4
wisselbare stukken per pagina; zie
`docs\specs\schermpartituur.md` §2.1.

Ontbreekt de bijbehorende `{bron}.translit-*.svg`, dan exporteert
`pdf.cmd` die SVG onderweg (MuseScore bij `.mvsa`). Op de site volgt
het **download-icoon** de translit-knoppen (geen knop → basis-PDF;
**Ксл→Latn** kiest de PDF `translit-latn`, **Nls→Кирл** de PDF
`translit-cyrl`). `check --strict`
eist de translit-PDF’s nog niet; wél de basis-`index.md.pdf`.

Dit commando hoort niet bij `products` of `products --kinds all`. Voor de
site hoef je het niet zelf te draaien: GitHub bouwt de blad-PDF's met
dezelfde code (zie [Op de site](#op-de-site)). **Volgorde:** eerst catalogus-siblings vernieuwen met
[products](../products/) (`.vsa.svg` en eventuele translit-SVG’s), daarna pas `pdf.cmd`. Zo gebruikt de
pagina-PDF de verse product-SVG’s. Partituren (`.mvsa`) tekent de eigen muziekrenderer zelf; een
handgemaakt print-blad (`.print.mscz.svg`) gebruikt `pdf.cmd` zoals het is. Ontbreekt of is een sibling-SVG
verouderd (herkomststempel past niet bij de bron), dan exporteert
`pdf.cmd` die SVG nog lokaal opnieuw — dat is noodhulp, geen vervanging
van `products`. Gewijzigde koormap-`index.md` meenemen na een git-edit:
[products-changed](../products-changed/). De pagina-PDF maak je lokaal
uit de **notatiebronnen**, de sibling-SVG’s en de Markdown-layout.
MuseScore 4 is
nodig voor `.mvsa`/`.mscz`-SVG-export (en dus zodra de pagina zulke
bronnen of `pdf-bijelkaar` gebruikt).

**Proef (`--proef`).** Wil je snel zien hoe een `index.md` als PDF uitpakt,
draai dan `scripts\pdf.cmd <pad> --proef`. Het commando bouwt de PDF's
opnieuw en laat zien:

* een **plaatje** met alle varianten naast elkaar (gewoon, latn, cyrl, beide)
  in `generated\proef\<mapnaam>.png`; het opent vanzelf op Windows
  (`--niet-openen` slaat dat over);
* een **tabel** per variant: bladzijden, lettergrootte (eigen renderer) en per
  stuk het aantal systemen (`sys`) en de regelbreedte (`@1150`);
* **LET OP-regels** bij een andere indeling per variant, letters kleiner dan
  10 pt, een `pdf-bijelkaar`-blad dat niet op één bladzijde past, of een
  verschillend aantal bladzijden per variant.

Met `--alle-weergaven` komen ook de varianten Noten, Noten + VSA en MuseScore
in de proef. Er wordt niets in de bronnen gewijzigd. Verouderde PDF's ruim je
op met [pdf-opruimen](../pdf-opruimen/).

**Uitvoer:** standaard tellingen vooraan (`  3  pdf-geschreven`,
`  1  overgeslagen`, `  0  mislukt`) en `OK  pdf`. Per-PDF-regels en
tussenstappen alleen met `--verbose`. Bewuste skips: magenta `SKIP`.

Catalogus-leaves: ontwerp en restmijlpalen in
`docs/plans/catalogus-index-md-pdf.md`.

**Gebreken:** als de catalogus-leaf (of via overerving de variant- of
zangstuk-`_index`, of via `bieb` op een koormap) effectief `gebreken`
heeft, zet `pdf.cmd` op elke pagina van `index.md.pdf` en van de
translit-PDF’s een kopstrook plus watermark met de vaste tekst
«Gebreken - niet als definitief gebruiken». Eerst sibling-SVG’s via
[products](../products/) vernieuwen, dan pas `pdf.cmd`. Handleiding:
[Status en check](../../publiceren/status-en-check/).

Het **download-icoon** gebruikt die PDF’s. De site stelt een bestandsnaam voor:
frontmatter `pdf_bestandsnaam`; anders op een koormap `title`, op een catalogus-blad
de afgeleide bladtitel; anders de mapnaam — zie
`docs\specs\koormap-paginataal.md`. Bij actieve translit-knop krijgt de
voorgestelde naam het achtervoegsel « (translit Latn)» of « (translit Cyrl)»;
op schijf blijven de namen `index.md.pdf` / `index.md.translit-*.pdf`.
Zonder basis-`index.md.pdf` (en zonder enige translit-PDF) blijft het
download-icoon weg. Er is geen aparte browser-HTML-afdruk meer via de
navigatie (dat was hetzelfde als Ctrl+P).

Lange bladen (ook met translit: bronregel + transliteratie eronder)
worden op A4 **geschaald** op de breedte en zo nodig over meerdere
bladzijden gesneden. De snede valt tussen VSA-regels (of notenbalken),
niet door de letters van een regel heen.

Invoer volgt [bestand of map](../invoer-bestand-of-map/): één `.md` of een
map (recursief alle `index.md`). Korte paden mogen (`hemelum\…`,
`koormappen\hemelum\…`, …). `--all-koormappen` is suiker voor het pad
`content-source\koormappen`. Geen bevestigingsvraag op aantal pagina’s —
`pdf` draait meteen door.

**Contract (doelmodel):** de pagina-PDF volgt de koormap-Markdown. Shortcode
`pdf-bijelkaar` betekent: streef naar **één A4** voor de inhoud van dat blok.
Daarvoor exporteert de pijplijn de muziek in dat blok opnieuw met VSA-tooling
**`--compact`** (dichtere systeemafstand en marges), en zet koppen uit de
Markdown bij de notatie. De canonieke catalogus-`.mvsa.pdf`
blijft het losse oefenblad zonder die compact-override. Zie de specificatie
`docs\specs\koormap-paginataal.md` (§9).

**Afspraak (org):** kale muziek = SVG zonder catalogus-/titel-chrome;
koormap-`index.md.pdf` mag **niet** gebouwd worden door catalogus-PDF’s
te plakken (metadata-dubbeling). Richting: blad-SVG’s + Markdown-layout.
Later: tall scherm-SVG of Score-IR. Plan in VSA-tooling:
[kale-muziek-svg-en-uitgaven](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/plans/kale-muziek-svg-en-uitgaven.md).

**Huidige implementatie:** kale blad-SVG’s + koppen uit de Markdown op A4
(`index.md.pdf`, plus optioneel translit-varianten). Bron: `.mvsa` /
`.vsa` / `.mscz` in de catalogusmap — **geen** plakken van
catalogus-product-PDF’s. Translit-varianten gebruiken
`*.translit-latn.svg` / `*.translit-cyrl.svg`. Binnen `pdf-bijelkaar`: opnieuw
exporteren met `mvsa svg --compact`. Vereist MuseScore 4 (bij `.mvsa`/`.mscz`)
en `pymupdf`.

Catalogus-leaf **zonder** notatie (stub / `voorzien`, geen tekstblad): één
A4 met de afgeleide titel en de tekst dat het blad voorzien is. Zelfde
bestand `index.md.pdf`, zodat het **download-icoon** werkt.
`bieb accepteer --stub` maakt die PDF meteen mee.

Catalogus-leaf met alleen een **tekstblad** (`.tekstblad.pdf`): titel uit
het tekstblad-frontmatter, toelichting uit gewone alinea’s in de leaf-`index.md`,
daarna de getrimde inhoud van het tekstblad-PDF (onderste witruimte weg),
idealiter op één A4.

## Op de site

Blad-PDF's staan niet in git. Na een wijziging op `development` of een
samenvoeging naar `main` bouwt GitHub ze en zet ze op Cloudflare R2; zelf
uploaden is niet nodig. Zie
[Blad-PDF op R2](../../publiceren/blad-pdf-op-r2/).

## Inzetregel boven VSA-stukken

Staat een stuk als **VSA-notatie** op het blad, dan komt erboven een kleine
regel met de beginnoten zoals genoteerd, bijvoorbeeld
`F majeur; SATB: A,F,C-,F- (mi,do,so-,do-)`: de toonsoort, de notennamen en
tussen haakjes do-re-mi. Een `+` of `-` betekent een octaaf boven of onder
het do-octaaf; mol en kruis staan als `♭` en `♯` (`B♭`, `F♯`). Is alleen de melodie bekend, dan bijvoorbeeld
`F majeur; A (mi)`.
Bij een partituur staat er geen regel. De noten berekent VSA-tooling; is
die te oud, dan meldt `pdf.cmd` dat en laat de regel weg. Werk dan je
VSA-tooling bij en draai `pdf.cmd` met `--force`.

Wie op de site de toonhoogte van Inzet verschuift, krijgt bij de downloadknop
de verschoven regel; de browser past de PDF dan aan. Het gebouwde bestand
verandert niet.

### Met of zonder inzetregel

Naast de downloadknop staat bij een pagina met een stuk in VSA-notatie de knop
**Inzetregel**: blauw = regel aan (scherm en download), grijs = uit. Wat er
standaard aan staat, regel je in de frontmatter van de `index.md` van die
pagina:

```yaml
pdf_inzetregel: true
```

`true` = standaard met regel, `false` = standaard zonder regel. Zonder deze
regel in de frontmatter geldt `false`. Je hoeft de PDF niet opnieuw te maken.
De keuze werkt bij de downloadknop op de site; het bestand `index.md.pdf` zelf
bevat de regel altijd.

# OPTIONS

| Optie              | Betekenis                                                                          |
| ------------------ | ---------------------------------------------------------------------------------- |
| `--all-koormappen` | Suiker: zelfde als pad `content-source\koormappen`                                 |
| `--force`          | Opnieuw schrijven, ook als de PDF nieuwer lijkt dan de bronnen                     |
| `-y`, `--yes`      | Geaccepteerd voor `fix`/`products` (pdf vraagt zelf geen bevestiging)              |
| `-v`, `--verbose`  | Per-PDF-regels en tussenstappen                                                    |

# EXAMPLES

Vredeslitanie (NL + KSL in `pdf-bijelkaar`):

```cmd
scripts\pdf.cmd hemelum\liturgie-zondag\vredeslitanie
```

Hele zondagsliturgie-map:

```cmd
scripts\pdf.cmd hemelum\liturgie-zondag
```

Catalogus-leaf (kort t.o.v. catalogus):

```cmd
scripts\pdf.cmd tweede-antifoon\weekdagen\hemelum
```

# WHEN

Je hebt de shortcodes op een slot-pagina gezet of gewijzigd en wilt de
**download-icoon** lokaal (`serve`) een actuele pagina-PDF geven, of het
blad vooraf wilt bekijken. Ook vóór
push/PR: `check --strict` eist lokaal die PDF bij bladen met
`bieb`/`muziek` waar een notatiebron bestaat — zie [check](../check/). Na een
notatiewijziging: eerst [products](../products/) voor die bronnen, dan
`pdf.cmd` voor de bladermap-pagina’s die ernaar verwijzen.

# SEE ALSO

- [products](../products/) — sibling-SVG’s en andere catalogus-afgeleiden
- [Koormap-blad schrijven](/handleiding/start/koormap-blad/) — spiekbriefje voor shortcodes
- [Catalogus en koormappen](/handleiding/start/catalogus-en-koormappen/)
- Spec: `docs\specs\koormap-paginataal.md` in de repository
- Plan catalogus-leaves: `docs\plans\catalogus-index-md-pdf.md`

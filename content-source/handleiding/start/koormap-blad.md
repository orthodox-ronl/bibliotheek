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
| `bieb` | Muziek (en desgewenst titel of bron) uit de catalogus |
| `kop` | Bladtitel of rubriek (standaard: midden, groot) |
| `witruimte` | Extra ruimte tussen onderdelen (standaard: middel; ook `klein` / `groot`) |
| `pdf-bijelkaar` | In de download: dit blok bij voorkeur op **één** A4 |
| `pdf-pagina` | In de download: hier begint een **nieuw** A4-blad |

Op het web zie je geen bladscheiding door `pdf-pagina`; alles staat onder
elkaar. Alleen het **download-icoon** (en eventuele translit-PDF’s) gebruikt
die bladindeling, via `index.md.pdf` / `index.md.translit-*.pdf` naast de
Markdown.

### Muziek uit de catalogus

Alleen muziek (kort, met afsluitende `/>`):

```markdown
{{</* bieb id="ektinia/vrede/hemelum" */>}}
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

### Streepjesnotatie of partituur

Sommige muziekstukken hebben twee weergaven: VSA (Vereenvoudigde Slavische
Accentnotatie, de streepjesnotatie) en de partituur met notenbalken. Zonder
extra woord toont de koormap de weergave uit de `index.md` van het
muziekstuk, en anders VSA. Wil je op jouw koormap de andere, zet het erbij:

```markdown
{{</* bieb id="tropaar/zondag-toon-4/hemelum" weergave="partituur" />}}
```

De zanger kan op de website zelf wisselen met de knop **VSA | Partituur**.
Het download-icoon volgt die keuze: `pdf.cmd` maakt daarvoor naast
`index.md.pdf` voor elke andere keuze een bestand
`index.md.weergave-….pdf`. Zet niet meer dan **4** wisselbare stukken op één
pagina; bij meer meldt `check` een probleem en moet er eerst opnieuw over
nagedacht worden.

### VSA of ander schrift proberen

Wil je op jouw koormap streepjesnotatie, of de tekst in een ander schrift
(`schrift="cyrl"` of `schrift="latn"`), zet het bij de `bieb`-regel:

```markdown
{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" weergave="vsa" */>}}
{{</* bieb id="kondak/moeder-gods-toon-6/hemelum" schrift="cyrl" */>}}
```

Of dat kan, hangt af van de bron van het muziekstuk:

| Bron in de catalogus | `weergave="vsa"` en `schrift=` |
| --- | --- |
| `.vsa` | Kan direct |
| `.mvsa` (zonder `.vsa`) | Kan; de streepjesnotatie wordt dan voor je gemaakt |
| alleen MuseScore (`.mscz`) | Kan niet |

Bij een `.mvsa` maken `pdf.cmd` en `serve.cmd` het ontbrekende plaatje zelf.
Voor je commit: draai `scripts\fix.cmd` en commit de nieuwe bestanden
(`….mvsa.vsa…` in de catalogusmap) mee. Pas die bestanden nooit zelf aan;
wijzig de `.mvsa`. Haal je de regel weer weg, dan ruimt `fix` ze op.
De streepjesnotatie geeft één zangregel; kijk bij een rijk meerstemmig stuk
of het resultaat bruikbaar is.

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

{{</* bieb id="ektinia/eerste-kleine/hemelum" */>}}

{{</* witruimte groot */>}}

{{</* kop */>}}Малая ектения{{</* /kop */>}}

{{</* bieb id="ektinia/eerste-kleine/hemelum-ksl" */>}}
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
{{</* bieb id="ektinia/vrede/hemelum" */>}}
{{</* bieb id="ektinia/vrede/hemelum-ksl" */>}}
{{</* /pdf-bijelkaar */>}}
```

Elk op een **eigen** blad: laat `pdf-bijelkaar` weg en zet
`{{</* pdf-pagina */>}}` tussen de twee `bieb`-regels.

Compositie met rubrieken (zoals alleluia-tonen):

```markdown
{{</* kop */>}}(9b) Alleluia{{</* /kop */>}}

{{</* pdf-bijelkaar */>}}
{{</* kop links middel */>}}Toon 1{{</* /kop */>}}
{{</* bieb id="alleluia/toon-1-kiev/groningen" */>}}
{{</* kop links middel */>}}Toon 2{{</* /kop */>}}
{{</* bieb id="alleluia/toon-2-kiev/groningen" */>}}
{{</* /pdf-bijelkaar */>}}
```

Na wijzigingen aan shortcodes of volgorde: draai
[pdf](../../scripts/pdf/) opnieuw voor die slot-pagina, anders
blijft de oude download staan.

### Niet gebruiken op een koormap-blad

| Oud of elders | Gebruik hier |
| --- | --- |
| `pagebreak`, `pagina`, `keep-together`, `print-only`, `web-only` | Verwijderd; gebruik `pdf-pagina` / `pdf-bijelkaar` |
| VSA-demo-directives zoals `:::include` | `bieb` |
| HTML voor titels (`<h1 style=…>`, class `koormap-tussenkop`) | `kop` |

## Voorbeelden in de site

Proefslots die deze taal al gebruiken:

- [Vredeslitanie (zondag)](/koormappen/hemelum/liturgie-zondag/01-vredeslitanie/)
- [Eerste kleine litanie (zondag)](/koormappen/hemelum/liturgie-zondag/03-eerste-kleine-litanie/)
- [Alleluia (zondag)](/koormappen/hemelum/liturgie-zondag/09-prokimen-alleluia/)

{{< navbuttons "Catalogus en koormappen|/handleiding/start/catalogus-en-koormappen/" "pdf|/handleiding/scripts/pdf/" >}}

---
title: "Shortcodes: naslag"
linkTitle: "Shortcodes"
weight: 27
---

# Shortcodes: naslag

Alle shortcodes die je in een **koormap-blad** kunt gebruiken, met alle
opties. Een shortcode is een opdracht tussen `{{</*` en `*/>}}` in een
`index.md`. Wil je stap voor stap een blad maken, begin dan bij
[Koormap-blad schrijven](../koormap-blad/).

## Overzicht

| Shortcode | Waarvoor | Opties |
| --- | --- | --- |
| [`bieb`](#bieb) | Muziek of gegevens uit de catalogus | `id`, `weergave`, `schrift`, `uitlijning`, `regelbreedte`, `systemen` |
| [`muziek`](#onderdelen) | De muziek van het stuk (binnen een `bieb`-blok) | dezelfde als `bieb`, zonder `id` |
| [`titel`, `bron`, `copyright`, `colofon`](#onderdelen) | Gegevens van het stuk (binnen een `bieb`-blok) | geen |
| [`veld`](#veld) | Een veld uit de gegevens van het stuk | de naam van het veld |
| [`kop`](#kop) | Bladtitel of rubriek | uitlijning, grootte |
| [`tussenregel`](#tussenregel) | Korte opvallende regel | geen |
| [`witruimte`](#witruimte) | Ruimte tussen onderdelen | grootte |
| [`pdf-pagina`](#pdf-pagina) | Nieuw A4-blad in de download | geen |
| [`pdf-bijelkaar`](#pdf-bijelkaar) | Blok zo mogelijk op een A4 in de download | `tussenruimte`, `size` |
| [`param`](#param) | Een veld van de pagina zelf | de naam van het veld |
| [`table-plain`](#table-plain) | Tabel zonder schuifbalk | geen |
| [`e-mail`](#e-mail) | Het woord "e-mail" als mailkoppeling | geen |

## Zo schrijf je een shortcode

| Vorm | Voorbeeld |
| --- | --- |
| Los (zonder inhoud) | `{{</* pdf-pagina */>}}` |
| Los, voor `bieb` (altijd met `/`) | `{{</* bieb id="ektinia/vrede/hemelum" /*/>}}` |
| Blok (openen en sluiten) | `{{</* kop */>}}Toon 1{{</* /kop */>}}` |

- Een optie met een naam schrijf je als `naam="waarde"`.
- Woorden zonder naam (bij `kop` en `witruimte`) zet je los, met spaties
  ertussen.
- Een onbekende waarde geeft een foutmelding met het regelnummer.
- Wat tussen `<!--` en `-->` staat, komt niet in de download.

## bieb

`{{</* bieb */>}}` haalt een stuk uit de catalogus. Er zijn twee vormen:

```markdown
{{</* bieb id="ektinia/vrede/hemelum" /*/>}}

{{</* bieb id="ektinia/vrede/hemelum" */>}}
{{</* kop */>}}{{</* titel */>}}{{</* /kop */>}}
{{</* muziek */>}}
{{</* /bieb */>}}
```

De eerste toont alleen de muziek. De tweede is een **blok**: wat erin staat,
hoort bij dat stuk.

| Optie | Waarden | Wat het doet | Standaard |
| --- | --- | --- | --- |
| `id` | `zangstuk/variant/uitvoeringsvorm`, eventueel met `@sectie-id` | Welk stuk. `@sectie-id` toont alleen die sectie van een `.mvsa` | verplicht |
| `weergave` | `vsa`, `partituur`, `noten-vsa`, `musescore` | Waarmee het stuk opent: `vsa` = streepjesnotatie, `partituur` = noten, `noten-vsa` = noten met streepjes, `musescore` = oude naam voor `partituur` | wat bij het stuk zelf staat |
| `schrift` | `latn`, `cyrl` | Tekst vast in Latijns of Cyrillisch schrift. Niet samen met `weergave="partituur"` of `@sectie-id`; het stuk moet een `.vsa`-plaatje hebben | niet vast; de zanger kiest zelf |
| `uitlijning` | `links`, `midden`, `rechts` | Plaats van een smal stuk op het blad | `links` |
| `regelbreedte` | getal van 200 tot en met 4000 | Alleen in de download: breedte van een notenregel. Groter = meer maten per regel en kleinere letters | `1150` |
| `systemen` | heel getal van 1 tot en met 12 | Alleen in de download: zoveel regels met noten. Niet samen met `regelbreedte` | niet gevraagd |

Een korte `bieb` met een ander `id` mag binnen een blok staan; het blok
zelf verandert daar niet van.

## Onderdelen

Binnen een `bieb`-blok haal je gegevens van hetzelfde stuk op.

| Shortcode | Andere schrijfwijze | Wat het toont |
| --- | --- | --- |
| `{{</* titel */>}}` of `{{</* title */>}}` | `{{</* bieb titel /*/>}}` | De titel, als gewone tekst (past in een `kop`) |
| `{{</* muziek */>}}` | `{{</* bieb muziek /*/>}}` | De muziek, met het knopje om te oefenen en te beluisteren |
| `{{</* bron */>}}` | `{{</* bieb bron /*/>}}` | Korte bronvermelding |
| `{{</* copyright */>}}` | `{{</* bieb copyright /*/>}}` | Korte regel over copyright of licentie |
| `{{</* colofon */>}}` | `{{</* bieb colofon /*/>}}` | Het hele colofon |
| `{{</* veld "pad" */>}}` | `{{</* bieb veld "pad" /*/>}}` | Een veld, zie hieronder |

`muziek` heeft de opties `weergave`, `schrift`, `uitlijning`,
`regelbreedte` en `systemen` (zie [`bieb`](#bieb)). Een eigen waarde gaat
voor die van het blok. De andere onderdelen hebben geen opties.

## veld

`{{</* veld "bron.uitgangspunt" */>}}` toont een veld uit de frontmatter
(de gegevens bovenaan) van het stuk.

| Optie | Waarden | Wat het doet |
| --- | --- | --- |
| eerste woord, of `pad="..."` | naam van het veld; punten voor velden in velden | Welk veld |

Zonder `bieb`-blok schrijf je:
`{{</* bieb id="ektinia/vrede/hemelum" veld "bron.uitgangspunt" /*/>}}`

## kop

`{{</* kop */>}}tekst{{</* /kop */>}}` zet een titel op het blad.

| Soort | Waarden | Standaard |
| --- | --- | --- |
| Uitlijning | `links`, `midden`, `rechts` | `midden` |
| Grootte | `groot`, `middel`, `klein` | `groot` |

Hoogstens een woord uit elke rij, in willekeurige volgorde:
`{{</* kop links middel */>}}Toon 1{{</* /kop */>}}`

In de `kop` mag ook `titel` of `param` staan.

## tussenregel

`{{</* tussenregel */>}}Eer aan de Vader ...{{</* /tussenregel */>}}`

Een korte regel tussen de stukken die moet opvallen (vet, links). Geen
opties. Het is geen kop: hij komt niet in een inhoudsopgave.

## witruimte

Lege regels in de tekst geven geen ruimte; `witruimte` wel.

| Waarde | Voorbeeld |
| --- | --- |
| `klein` | `{{</* witruimte klein */>}}` |
| `middel` (standaard) | `{{</* witruimte */>}}` |
| `groot` | `{{</* witruimte groot */>}}` |

## pdf-pagina

`{{</* pdf-pagina */>}}` begint in de **download** een nieuw A4-blad. Op de
site zie je er niets van. Geen opties.

## pdf-bijelkaar

`{{</* pdf-bijelkaar */>}}` ... `{{</* /pdf-bijelkaar */>}}` vraagt om dit
blok in de download op een A4 te zetten. De muziek wordt zo nodig kleiner.

| Optie | Waarden | Wat het doet | Standaard |
| --- | --- | --- | --- |
| `tussenruimte` | `0%` tot en met `100%` | Alleen in de download: welk deel van de extra ruimte tussen VSA-regels overblijft | `100%` |
| `size` | een getal, bijvoorbeeld `1.1` | Alleen op de site: grootte van de streepjesnotatie in het blok | `1` |

## param

`{{</* param title */>}}` toont een veld van **deze pagina** (van Hugo zelf),
bijvoorbeeld `title` of `linkTitle`. De naam is de enige optie. Een onbekende
naam geeft een fout bij het maken van de download.

## table-plain

`{{</* table-plain */>}}` ... `{{</* /table-plain */>}}` toont een tabel op
zijn gewone breedte, zonder eigen schuifbalk, bijvoorbeeld een
inhoudsopgave. Geen opties. Laat een lege regel tussen de shortcode en de
tabel.

## e-mail

`{{</* e-mail */>}}` wordt het woord "e-mail" als koppeling naar het adres
voor opmerkingen, met de naam van de pagina al ingevuld. Geen opties.

## Geen shortcode, wel op een koormap-blad

Een blok `::: vsa` ... `:::` met streepjesnotatie in de pagina zelf heeft
deze opties, achter `::: vsa`:

| Optie | Waarden | Standaard |
| --- | --- | --- |
| `uitlijning` | `links`, `midden`, `rechts` | `links` |
| `regelbreedte` | getal van 200 tot en met 4000 | `800` |

Meer uitleg: [`::: vsa`-blok](../koormap-blad/#-vsa-blok-uitlijning-en-regelbreedte).

---
title: "Omzetten: van-naar"
linkTitle: "Omzetten"
weight: 6
---

# Omzetten: van-naar

Overzicht van alle omzettingen tussen bestandsvormen. De commando's gaan ervan uit
dat je in de map `bibliotheek` op je pc werkt ([Wat heb je nodig](../start/wat-heb-je-nodig/))
en dat de bron in de catalogus staat of in de werkbank
([Welk brontype?](../welk-brontype/)). De secties per
brontype tonen alleen hun eigen rijen en verwijzen hierheen. Alle opties van
een commando staan in de naslag van de sectie en in de tooling-documentatie
([commando-overzicht](https://orthodox-ronl.github.io/VSA-tooling/reference/cli/)).

{{< niveau stap >}}
- Je hoeft deze commando's meestal **niet** zelf te typen. Voor de
  bibliotheek maakt `scripts\products.cmd` de producten die bij een bron
  horen, en `scripts\check.cmd --strict` controleert ze.
- Zelf een los commando gebruik je om te **bekijken** of te **proberen**
  (bijvoorbeeld een PDF voor jezelf), of om een bestand van elders om te
  zetten naar een bewerkbare vorm.
- Kolom *Waarom*: dat is de reden waarom je dit zou willen. Kolom *Let op*:
  wat je moet weten voordat je het doet.
{{< /niveau >}}

{{< niveau opties >}}
De rijen volgen de conversiematrix in VSA-tooling
(`docs/plans/mvsa-conversions.md`). Subcommando's zijn genoemd naar de
**uitvoer** (`mvsa mxl`, `mscz svg`, ...). Standaardproducten (`products`) zijn
niet hetzelfde als losse gereedschappen (bijvoorbeeld `vsa pdf`).
{{< /niveau >}}

## Wie maakt het: je pc, de renderer of de CI?

| Product | Waar |
| --- | --- |
| Notenplaatjes van een `.mvsa` (scherm en blad-pdf, ook transliteratie en secties) | De eigen muziekrenderer, bij het bouwen. Er is geen `.mvsa.svg` meer. |
| Geluid (`.mp3`) | Je eigen pc (eigen generator, geen MuseScore). `fix` maakt het; in de CI is een ontbrekende mp3 alleen een melding. |
| Blad-PDF's (`index.md.pdf`) | De Pages-bouw (GitHub). Lokaal alleen met `scripts\pdf.cmd` of `BIEB_PDF_LOKAAL=1`. |
| Overige producten (o.a. {{< formaat "vsa-svg" >}}, {{< formaat "vsa-mvsa" >}}, de schermpartituur {{< formaat "from-ir" >}} uit `.mvsa`) | Lokaal met `scripts\products.cmd`; daarna bron en producten samen committen. |

Zie ook [products](../scripts/products/) en [check](../scripts/check/). Wat
op jouw pc nog moet gebeuren, laat `scripts\plan.cmd` zien.

## Van `.vsa`

| Naar | Waarom | Commando | Let op |
| --- | --- | --- | --- |
| {{< formaat "vsa-svg" >}} | Het plaatje op de pagina | `vsa svg` (standaard via `products --kinds vsa`) | Opties voor transliteratie: `--translit`, `--translit-modus`, `--translit-alleen` |
| {{< formaat "vsa-mvsa" >}} | Meerstemmige schets (SATB) voor Oefenen en Beluisteren | `vsa mvsa --template ...` | Schets: controleren; `--melody` kiest de melodiestem |
| {{< formaat "mxl" "MusicXML (.mxl)" >}} | Playback, bijvoorbeeld voor Coria | `vsa mxl` | Optioneel `--syllabify` |
| {{< formaat "mp3" >}} (ook {{< formaat "ogg" >}}, {{< formaat "wav" >}}) | Beluisteren | `vsa audio` (standaard via `products --kinds audio`) | Eigen generator, geen MuseScore |
| {{< formaat "pdf" "PDF" >}} (partituur) | Een afdruk voor jezelf | `vsa pdf` | Los gereedschap, geen standaardproduct |

## Van `.mvsa`

| Naar | Waarom | Commando | Let op |
| --- | --- | --- | --- |
| {{< formaat "mvsa" >}} (opnieuw) | Schrijfwijze rechtzetten, transponeren, lettergreepstreepjes | `mvsa normalize`, `transpose --to`, `kuiser`, `syllabify` | `--dry-run` eerst |
| {{< formaat "mxl" "MusicXML (.mxl)" >}} | Playback | `mvsa mxl` | Coria-product |
| Schermpartituur ({{< formaat "from-ir" >}}) | Notatie op het scherm en de Inzet-knop | `mvsa score-ir --musicxml` | Lokaal; het tussenbestand {{< formaat "score-ir" >}} staat niet in git |
| {{< formaat "mscz" >}} | In MuseScore verder werken | `mvsa mscz` | `--layout` kiest het profiel |
| {{< formaat "pdf" "PDF" >}} | Afdruk | `mvsa pdf` | MuseScore nodig |
| {{< formaat "svg" "SVG" >}} | Plaatje om te bekijken | `mvsa svg --engine eigen` | Eigen muziekrenderer; geen vast product meer |
| {{< formaat "mp3" >}} / {{< formaat "ogg" >}} / {{< formaat "wav" >}} | Beluisteren | `mvsa mp3` enz. | |
| {{< formaat "vsa" >}} | Een stem als eenstemmig stuk ({{< formaat "mvsa-vsa" >}}) | `mvsa vsa --voice ID` | Regels E1-E6 |

## Van `.mscz`

| Naar | Waarom | Commando | Let op |
| --- | --- | --- | --- |
| {{< formaat "mscz" >}} (opnieuw) | Layout volgens de basispartituur-norm | `mscz normalize` (in de bibliotheek: `scripts\layout.cmd`) | Na elke MuseScore-wijziging |
| {{< formaat "mxl" "MusicXML (.mxl)" >}} | Coria | `mscz mxl` | MuseScore op je pc |
| {{< formaat "svg" "SVG" >}}, {{< formaat "pdf" "PDF" >}}, audio ({{< formaat "mp3" >}}) | Plaatje, afdruk, beluisteren | `mscz svg`, `pdf`, `mp3` | PDF is los gereedschap |
| {{< formaat "mvsa" >}} | Als tekst bewerken | `mscz mvsa` | **Bewerkvorm**: niet ongewijzigd in de catalogus; sibling `.mscz.mvsa` via `scripts\import-mvsa.cmd` |
| {{< formaat "lyrics" "Platte tekst" >}} | Zoekindex | `mscz text` | |
| Vergelijken | Controleren of `.mscz` en `.mvsa` bij elkaar passen | `mscz compare` | |

## Van `.mxl` / `.musicxml`

| Naar | Waarom | Commando | Let op |
| --- | --- | --- | --- |
| {{< formaat "mvsa" >}} | Als tekst bewerken | `mxl mvsa` | **Bewerkvorm** met waarschuwingsbanner |
| {{< formaat "mscz" >}} | In MuseScore verder werken | `mxl mscz` | |
| {{< formaat "mxl" >}} (opnieuw) | Playback-checklist halen | `mxl normalize`, controleren met `mxl validate` | |

## Handmatig en tekstblad

| Bron | Naar | Hoe |
| --- | --- | --- |
| Handmatig blad (`manueel: true`) | PDF | Zelf exporteren in MuseScore; geen automatische omzetting. Zie [Handmatig](../handmatig/). |
| `.tekstblad.md` | `.tekstblad.scherm.html` en A4-PDF | `scripts\products.cmd --kinds tekstblad`. Zie [Tekstblad](../tekstblad/). |

{{< navbuttons "Welk brontype?|/handleiding/welk-brontype/" "Handleiding|/handleiding/" >}}

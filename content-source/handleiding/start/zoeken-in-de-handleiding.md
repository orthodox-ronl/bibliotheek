---
title: "Zoeken in de handleiding"
linkTitle: "Zoeken in de handleiding"
weight: 86
nav_sort: weight
---

# Zoeken in de handleiding

Op elke pagina van de handleiding staat rechtsboven een **zoekknop**
(vergrootglas). Die zoekt **alleen in de handleiding**, niet in de catalogus.
Zoek je een zangstuk of uitvoeringsvorm, gebruik dan
[Zoeken in de catalogus](../zoeken/). In het zoekscherm staat daarvoor onderaan
een knop **Zoek ... ook in de catalogus**; die neemt je zoekterm mee.

## Twee manieren van zoeken

De zoekfunctie kiest zelf, aan de hand van wat je typt.

| Je typt | Wat er gebeurt | Voorbeelden |
| --- | --- | --- |
| **Gewone woorden** | Alle woorden moeten voorkomen, in elke volgorde. Een beginstuk telt mee (`kuis` vindt opkuisen). Verwante woorden tellen mee (`uv` vindt uitvoeringsvorm). Kleine typefouten worden opgevangen als er verder niets is | `speelplan`, `kuis`, `pull request` |
| **Een frontmatter-sleutel**, met of zonder dubbele punt | Je komt bovenaan uit bij het kopje van die sleutel op [Frontmatter-sleutels](../frontmatter-sleutels/): wat hij doet en welke waarden mogen | `weergave`, `weergave:`, `publicatiestatus` |
| **Syntax**: leestekens zoals `@`, `{`, `[`, `\|`, `--` | Je term wordt **letterlijk** gezocht, in de code van de handleiding. Hoofdletters tellen niet mee | `@tekst`, `{{</* bieb */>}}`, `--strict`, `\|:`, `[adem]` |

Bij syntax maakt het niet uit of je extra spaties of een ander streepje typt:
`@tekst` en `@ tekst` geven dezelfde plekken. Een lange streep (`—`) wordt
gelezen als `--`.

## Handige extra's

| Typ | Betekenis |
| --- | --- |
| `"vaste zin"` | Precies deze woorden, achter elkaar |
| `-woord` | Laat plekken met dit woord weg |
| `soort:naslag` | Alleen deze soort plek: `naslag`, `melding`, `begrip` of `uitleg` |
| `brontype:mvsa` | Alleen plekken uit de sectie van dit brontype |
| Een foutmelding plakken | De plekken waar de meeste woorden voorkomen komen bovenaan; meldingen eerst |

## Het resultaat

Elk resultaat toont het **kopje** waar de term staat, het pad en een stukje
tekst met je term gemarkeerd. Een klik springt naar dat kopje, ook in een tab.
Staat de tekst alleen bij **Alle opties**, dan opent de link in die stand en
staat er een label bij.

Boven de resultaten staat **Beperk tot:** met knoppen. Een zoekterm kan in
meer dan een categorie vallen: `pdf` is een bestandsformaat, een commando en
een onderdeel van shortcodes. Beweeg over een knop voor uitleg en hoeveel
plekken erin vallen. Een klik laat alleen die categorie zien; **Toon alles**
haalt het filter weg.

| Categorie | Plekken die... |
| --- | --- |
| Commando | een commando of script beschrijven |
| Shortcode | je term in een shortcode hebben (`{{</* ... */>}}`) |
| Directive | met `@` beginnen in een `.mvsa`, zoals `@tekst` |
| Bestandsformaat | je term als bestandsextensie hebben, zoals `.pdf` |
| Werktraject | een werktraject beschrijven |
| Naslag | naslagtabellen zijn |
| Foutmelding | een foutmelding of probleem uitleggen |
| Begrip | een vakwoord uitleggen |
| Uitleg | gewone uitleg zijn |

Naast het zoekveld staat een knop met een pijltje (**▾**): je laatste
zoekopdrachten, met onderaan **Geschiedenis wissen**. De geschiedenis staat
alleen in jouw browser.

## Aanvullen: synoniemen en index

Wil je dat een woord ook een ander woord vindt? Voeg een regel toe aan
`data\handleiding-zoek-synoniemen.yaml` (een groep woorden die hetzelfde
bedoelen). De index wordt opnieuw gebouwd door
`python scripts\build_zoek_index.py` (dat draait ook mee in `check`,
`products` en bij elke site-bouw). Staat de index er niet, dan meldt het
zoekscherm dat de zoekindex ontbreekt: draai dan dat commando.

De index wordt gemaakt van de **bron** van de handleiding, per kopje. Daarom
vind je ook syntax die op de gebouwde pagina anders eruitziet.

{{< navbuttons "Zoeken in de catalogus|/handleiding/start/zoeken/" "Begrippen|/handleiding/begrippen/" >}}

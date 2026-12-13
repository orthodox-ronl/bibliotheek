---
title: "mvsa"
linkTitle: "mvsa"
weight: 80
---

# mvsa

**mvsa** (meerstemmige VSA) is een **actief** publicatiespoor: canonieke
bron `{stam}.mvsa`, afgeleiden onder meer `{stam}.mvsa.mxl` (Coria),
`{stam}.mvsa.from-ir.musicxml` (scherm). Het notenplaatje tekent de eigen muziekrenderer.

## Waartoe

Meerstemmige notatie in tekstvorm bewerken en publiceren, met dezelfde
soort siblings als bij [VSA](../vsa/) (Coria) en
[Basispartituur](../basispartituur/) (scherm), maar vanuit `.mvsa`.

## Eindresultaat

| Rol | Bestand |
| --- | --- |
| Canonieke bron | `{stam}.mvsa` |
| Coria | `{stam}.mvsa.mxl` + `vsa-source-sha256` |
| Schermpartituur (Inzet) | `{stam}.mvsa.from-ir.musicxml` |

In één bladermap mag ook een basispartituur-`.mscz` staan; elk spoor houdt
eigen siblings bij. Import-siblings `{stam}.mscz.mvsa` horen bij
[import-mvsa](/handleiding/scripts/import-mvsa/), niet bij dit spoor.

## Wanneer wel / wanneer niet

**Wel:** meerstemmige bron die je in `.mvsa` onderhoudt (alleluia’s,
litanieën, …). **Niet** als enige bron: eenstemmig werk → [VSA](../vsa/);
alleen MuseScore → [Basispartituur](../basispartituur/).

## Bestanden en scripts

- Lokaal producten: [products (mvsa)](/handleiding/scripts/mvsa-products/)
- Controle: [check](/handleiding/scripts/check/) / CI
- Namen: [Publicatiecontrole](/handleiding/start/publicatiecontrole/)

## CI / handmatig

De notenplaatjes tekent de eigen muziekrenderer bij het bouwen (geen bestand, geen CI-stap); `.mxl`
en schermpartituur vernieuw je lokaal met `products --kinds mvsa`. Commit bron én siblings. Syntax: VSA-tooling
(`docs/specification-mvsa/`).

{{< navbuttons "Ingebedde VSA|/handleiding/werktrajecten/ingebedde-vsa/" "Werktrajecten|/handleiding/werktrajecten/" >}}

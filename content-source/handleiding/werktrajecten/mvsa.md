---
title: "mvsa"
linkTitle: "mvsa"
weight: 80
---

# mvsa

**mvsa** (meerstemmige VSA) is een **actief** publicatiespoor: canonieke
bron `{stam}.mvsa`, afgeleiden onder meer `{stam}.mvsa.mxl` (Coria),
`{stam}.mvsa.from-ir.musicxml` (scherm) en `{stam}.mvsa.svg` (koormap-web).

## Waartoe

Meerstemmige notatie in tekstvorm bewerken en publiceren, met dezelfde
soort siblings als bij [VSA](../vsa/) (Coria) en
[Basispartituur](../basispartituur/) (scherm), maar vanuit `.mvsa`.

## Eindresultaat

| Rol | Bestand |
| --- | --- |
| Canonieke bron | `{stam}.mvsa` |
| Coria | `{stam}.mvsa.mxl` + `vsa-source-sha256` |
| Score-IR en schermpartituur | `{stam}.mvsa.score-ir.json`, `{stam}.mvsa.from-ir.musicxml` |
| Koormap-SVG | `{stam}.mvsa.svg` + `vsa-source-sha256` (muziek-only; shortcode `muziek`) |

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

De notenplaatjes (SVG) maakt de CI (workflow «Producten in CI», resultaat als pull request); `.mxl`,
Score-IR en schermpartituur vernieuw je lokaal met `products --kinds mvsa`. Commit bron én siblings. Syntax: VSA-tooling
(`docs/specification-mvsa/`).

{{< navbuttons "Ingebedde VSA|/handleiding/werktrajecten/ingebedde-vsa/" "Werktrajecten|/handleiding/werktrajecten/" >}}

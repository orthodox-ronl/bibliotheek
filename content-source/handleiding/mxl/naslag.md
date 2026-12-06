---
title: "MusicXML naslag"
linkTitle: "Naslag"
weight: 50
---

# MusicXML naslag

Referentie voor MusicXML in de bibliotheek, in tabellen. Bron: de CLI-referentie `mxl` en `scripts\opkuisen.cmd`. Bij verschil wint de bron.

## Bestand

| Onderwerp | Regel |
| --- | --- |
| Extensies | `.mxl` (ingepakt), `.musicxml`, `.xml` |
| Rol in de werkbank | Invoer |
| Rol in de catalogus | Product: `{stam}.mscz.mxl`, `{stam}.mvsa.mxl`; nooit bron |

## Commando's

| Commando | Doel |
| --- | --- |
| `mxl mvsa` | Naar `.mvsa` (werkbank-bewerkvorm) |
| `mxl mscz` | Naar `.mscz` (eerst partituur-layout) |
| `mxl validate --profile {satb,mono}` | Lees-gate |
| `mxl normalize [--apply-timing]` | Playback-MXL schrijven |
| `mxl kuiser` | Nog zonder specificatie |
| `scripts\opkuisen.cmd <pad> [opties]` | Herkomstanalyse en inhoudsopkuis |
| `scripts\layout.cmd <pad> -o doel.mscz` | Naar basispartituur |

## Opties van opkuisen

| Optie | Betekenis |
| --- | --- |
| `--analyze`, `--dry-run` | Alleen rapport |
| `-o` | Uitvoerpad (meestal onder `input\_werk\`) |
| `--layout` | Daarna normaliseren |
| `--assume <soort>` | Herkomst afdwingen |
| `-y` | Zonder bevestiging bij een map |

## Invoerformaten van opkuisen

| Extensie | Ondersteund |
| --- | --- |
| `.mxl`, `.musicxml`, `.xml` | Ja |
| `.mscz`, `.mscx` | Ja |
| `.vsa` | Alleen rapport |
| `.mvsa` | Herkend, geen opkuis |
| `.cap`, `.capx` | Geweigerd |
| `*.print.mscz` | Geweigerd |

## Opties van mxl mvsa

| Optie | Waarden |
| --- | --- |
| `--pitch` | `doremi`, `a-g`, `vsa`, `ag-vsa` (default) |
| `--octave-style` | `@oct` (default), `none`, `marker` |
| `--section` | Sectie-id; default `schets` |
| `--no-align` | Geen kolomuitlijning |

{{< navbuttons "Als het misgaat|/handleiding/mxl/als-het-misgaat/" "MusicXML|/handleiding/mxl/" >}}

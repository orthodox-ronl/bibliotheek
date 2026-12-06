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

{{< commandos >}}
{{< commando "mxl mvsa" "naar .mvsa" >}}
Zet een MusicXML-bestand om naar een {{< formaat "mvsa" >}} als werkbank-bewerkvorm. Opties staan onder [Opties van mxl mvsa](#opties-van-mxl-mvsa).

```cmd
mxl mvsa bestand.mxl --pitch doremi
```
{{< /commando >}}
{{< commando "mxl mscz" "naar .mscz" >}}
Eerst de partituur-opmaak (SA/TB), dan MuseScore. In de bibliotheek liever `scripts\layout.cmd`.

```cmd
mxl mscz bestand.mxl -o lied.mscz
```
{{< /commando >}}
{{< commando "mxl validate --profile {satb,mono}" "controleert of het bestand leesbaar is" >}}
Een lees-controle; wijzigt niets.

```cmd
mxl validate bestand.mxl --profile satb
```
{{< /commando >}}
{{< commando "mxl normalize [--apply-timing]" "schrijft playback-MXL" >}}
Brengt het bestand in de vorm die Coria nodig heeft.
{{< /commando >}}
{{< commando "mxl kuiser" "nog zonder specificatie" >}}
Nog niet bruikbaar voor beheer.
{{< /commando >}}
{{< commando "scripts\opkuisen.cmd PAD" "herkomstanalyse en inhoudsopkuis" >}}
Kijkt uit welk programma het bestand komt en ruimt de inhoud op. Opties en invoerformaten staan hieronder.

```cmd
scripts\opkuisen.cmd content-source\input\musescore\lied.mxl --analyze
```
{{< /commando >}}
{{< commando "scripts\layout.cmd PAD -o doel.mscz" "naar basispartituur" >}}
De aanbevolen route in de bibliotheek. Zie [mscz-naslag](../../mscz/naslag/#commandos).
{{< /commando >}}
{{< /commandos >}}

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

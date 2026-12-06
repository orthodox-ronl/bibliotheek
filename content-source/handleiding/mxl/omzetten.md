---
title: "MusicXML omzetten"
linkTitle: "Omzetten"
weight: 25
---

# MusicXML omzetten

**Wat je nu doet:** uit een MusicXML-bestand een bron maken die je in de bibliotheek kunt bijhouden. Totaaloverzicht: [Omzetten: van-naar](../../omzetten/#van-mxl--musicxml).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, MuseScore 4 hebt voor de MuseScore-route, en het bestand in de werkbank staat ([Binnenhalen](../binnenhalen/)).

{{< niveau stap >}}
| Je wilt... | Commando |
| --- | --- |
| Verder bewerken in MuseScore | `scripts\layout.cmd bestand.mxl -o STAM.mscz` |
| Meerstemmig als tekst bijhouden | `mxl mvsa bestand.mxl` ({{< begrip "mvsa" ".mvsa" >}}) |
| Alleen controleren | `mxl validate bestand.mxl --profile satb` |

Het resultaat van `mxl mvsa` is een **bewerkvorm** met een waarschuwing bovenaan; pas die op voordat je hem in de catalogus zet.
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Commando | Opmerking |
| --- | --- | --- |
| {{< formaat "mvsa" >}} | `mxl mvsa [--pitch doremi\|a-g\|vsa\|ag-vsa] [--do PITCH] [--octave-style @oct\|none\|marker] [--section S] [--no-align]` | Standaard `ag-vsa`; `--pitch vsa` geeft een `.vsa.mvsa` |
| {{< formaat "mscz" >}} | `mxl mscz [-o uit.mscz]` | Eerst partituur-layout (SA/TB), dan MuseScore |
| {{< formaat "mscz" >}} met opmaak | `scripts\layout.cmd` | Aanbevolen route in de bibliotheek |
| {{< formaat "mxl" "Playback-MXL" >}} | `mxl normalize [--apply-timing]` | Voor Coria |
| Controle | `mxl validate [--profile satb\|mono]` | |

Verlies: een rondje `.mscz` naar `.mxl` en terug behoudt de opmaak niet; werk in de bron.
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/mxl/binnenhalen/" "Opnemen en publiceren|/handleiding/mxl/opnemen-en-publiceren/" >}}

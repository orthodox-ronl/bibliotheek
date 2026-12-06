---
title: "MusicXML maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
---

# MusicXML maken en wijzigen

**Wat je nu doet:** een MusicXML-bestand maken, of begrijpen waarom je dat meestal niet met de hand doet.

**Dit gaat ervan uit dat** je een notatieprogramma hebt dat MusicXML kan exporteren (MuseScore 4 of een ander programma) en in de map `bibliotheek` werkt
([Wat heb je nodig](../../start/wat-heb-je-nodig/)).

{{< niveau stap >}}
Een `.mxl` bewerk je niet met de hand; je exporteert het uit een programma.
1. Open het stuk in je notatieprogramma en exporteer als MusicXML (`.mxl` of `.musicxml`).
2. Zet het bestand in de werkbank en ga verder bij [Binnenhalen](../binnenhalen/).

Wil je het stuk in de bibliotheek bijhouden? Kies dan een bron die je wel kunt bewerken: [MuseScore](../../mscz/) of, als tekst, [mvsa](../../mvsa/) of [VSA](../../vsa/).
{{< /niveau >}}

{{< niveau opties >}}
| Doel | Gereedschap | Opmerking |
| --- | --- | --- |
| Controleren of een `.mxl` bruikbaar is | `mxl validate <pad> --profile satb\|mono` | Leest: monofone parts, volgorde van noten, Coria-eisen, bronvermelding |
| Playback-bestand schrijven (Coria) | `mxl normalize <pad> -o uit.mxl [--apply-timing]` | Splitst stemmen, schrijft een pianopart, schoont op; `--apply-timing` ook reciteertoon en pauzes |
| Opschonen | `mxl kuiser` | Nog zonder specificatie; gebruik `scripts\opkuisen.cmd` |

In de catalogus is `{stam}.mscz.mxl` / `{stam}.mvsa.mxl` een afgeleide: wijzig de bron en laat het opnieuw maken.
{{< /niveau >}}

{{< navbuttons "MusicXML|/handleiding/mxl/" "Binnenhalen|/handleiding/mxl/binnenhalen/" >}}

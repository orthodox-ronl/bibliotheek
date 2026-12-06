---
title: "MusicXML"
linkTitle: "MusicXML"
weight: 33
---

# MusicXML

{{< begrip "musicxml" "MusicXML" >}} (`.mxl`, `.musicxml`) is een uitwisselformaat voor muzieknotatie dat bijna elk notatieprogramma kan lezen en
schrijven. In de bibliotheek heeft het twee rollen: **invoer** in de {{< begrip "werkbank" >}} (een partituur uit een ander programma of van een site, als
MusicXML) en **product** in de catalogus (het afspeelbestand voor {{< begrip "coria" >}}). Als bron in de catalogus gebruik je het niet: dat is een `.mscz`,
`.mvsa` of `.vsa`.

Deze sectie gaat ervan uit dat je in de map `bibliotheek` op je pc werkt ([Wat heb je nodig](../start/wat-heb-je-nodig/)). Het maakt niet uit uit
welk programma of van welke site het bestand komt.

{{< niveau stap >}}
Je hebt een MusicXML-bestand. Eerst wordt het opgeschoond ({{< begrip "kuisen" >}}), daarna maak je er een MuseScore-bestand van dat je verder kunt bewerken, of een `.mvsa` als je meerstemmig werk liever als tekst bijhoudt.
{{< /niveau >}}

{{< niveau opties >}}
Ingang voor `.mxl`/`.musicxml`/`.xml`. Commando's: `scripts\opkuisen.cmd` (herkomstanalyse en inhoudsfixes), `scripts\layout.cmd` (naar basispartituur),
`mxl mvsa`, `mxl mscz`, `mxl validate`, `mxl normalize`. Het `.mxl`-product in de catalogus heet `{stam}.mscz.mxl` of `{stam}.mvsa.mxl` en is een afgeleide.
{{< /niveau >}}

## Wat wil je doen?

| Ik wil... | Ga naar |
| --- | --- |
| Zelf een MusicXML-bestand maken of aanpassen | [Maken en wijzigen](maken-en-wijzigen/) |
| Een MusicXML-bestand van elders bruikbaar maken | [Binnenhalen](binnenhalen/) |
| Er MuseScore of een tekstvorm van maken | [Omzetten](omzetten/) |
| Het stuk in de catalogus zetten | [Opnemen en publiceren](opnemen-en-publiceren/) |
| Een melding begrijpen | [Als het misgaat](als-het-misgaat/) |
| Opties opzoeken | [Naslag](naslag/) |

{{< navbuttons "Binnenhalen|/handleiding/mxl/binnenhalen/" "Naslag|/handleiding/mxl/naslag/" >}}

---
title: "mvsa"
linkTitle: "mvsa"
weight: 31
---

# mvsa

Een **`.mvsa`** is de {{< begrip "mvsa" "meerstemmige tekstnotatie" >}} van de bibliotheek: een lyrics-regel met de gezongen
tekst, plus een regel per stem (sopraan, alt, tenor, bas) met alleen de toonhoogte. Het is een gewoon tekstbestand dat
je in VS Code typt. Voor eenstemmig werk gebruik je [VSA](../vsa/); voor werk dat je liever visueel opmaakt
[MuseScore](../mscz/).

Deze sectie gaat ervan uit dat je in de map `bibliotheek` op je pc werkt
([Wat heb je nodig](../start/wat-heb-je-nodig/)) en dat je `.mvsa`-bestanden in de {{< begrip "catalogus" >}} staan, in
`content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`. Komt je bestand van elders: [Binnenhalen](binnenhalen/).

{{< niveau stap >}}
Je typt de tekst één keer en daaronder de stemmen. Een script controleert of alles netjes samen telt
(`mvsa validate`). Uit het bestand worden daarna het plaatje, het afspeelbestand voor {{< begrip "coria" >}} en een
eenstemmige schets gemaakt.
{{< /niveau >}}

{{< niveau opties >}}
`.mvsa` is canonieke bron voor een leaf zonder `.mscz`-bron. Productiespoor: `{stam}.mvsa.mxl` (Coria),
`.mvsa.from-ir.musicxml` (scherm). Het notenplaatje tekent de eigen muziekrenderer uit de `.mvsa`; er is geen `.mvsa.svg` meer. Normatieve spec:
{{< vsadoc "specification-mvsa" "VSA-tooling: specificatie mvsa" >}} (draft v0); naslag: [Naslag](naslag/). Werktraject: [mvsa](../werktrajecten/mvsa/).
{{< /niveau >}}

## Wat wil je doen?

| Ik wil... | Ga naar |
| --- | --- |
| Een `.mvsa` typen of wijzigen | [Maken en wijzigen](maken-en-wijzigen/) |
| Een bestand van elders (MuseScore, MusicXML, ...) als `.mvsa` binnenhalen | [Binnenhalen](binnenhalen/) |
| Er een plaatje, MusicXML, MuseScore of audio van maken | [Omzetten](omzetten/) |
| Het stuk in de catalogus en de koormap zetten | [Opnemen en publiceren](opnemen-en-publiceren/) |
| Een melding begrijpen | [Als het misgaat](als-het-misgaat/) |
| Een directive, commando of term opzoeken | [Naslag](naslag/) |

## Wanneer wel en wanneer niet

| Wel `.mvsa` | Niet `.mvsa` |
| --- | --- |
| Meerstemmig stuk (alleluia, litanie) dat je als tekst wilt onderhouden en vergelijken in git | Eenstemmig stuk: [VSA](../vsa/) |
| Eén gezongen tekst over vier stemmen, eventueel met transliteratie | Een partituur die je alleen visueel in MuseScore bewerkt: [MuseScore](../mscz/) |

{{< navbuttons "Maken en wijzigen|/handleiding/mvsa/maken-en-wijzigen/" "Naslag|/handleiding/mvsa/naslag/" >}}

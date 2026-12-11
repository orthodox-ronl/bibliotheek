---
title: "MuseScore"
linkTitle: "MuseScore"
weight: 32
aliases:
  - /handleiding/partituur/
---

# MuseScore

Een **MuseScore-bestand** (`.mscz`) is de bron voor een zangstuk dat je in
{{< begrip "mscz" "MuseScore" >}} opmaakt: meerstemmig werk, of een stuk dat je liever visueel
bewerkt dan als tekst. Een `.mscz` in de catalogus heet een
{{< begrip "basispartituur" >}}: MuseScore 4 in de standaardopmaak van de bibliotheek.

Deze sectie gaat ervan uit dat je MuseScore 4 hebt en in de map `bibliotheek` op je pc werkt
([Wat heb je nodig](../start/wat-heb-je-nodig/)), en dat je `.mscz` in de {{< begrip "catalogus" >}}
staat, in `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`. Komt je bestand van
elders (een andere site, een andere repository, een ander programma): begin bij
[Binnenhalen](binnenhalen/).

{{< niveau stap >}}
Je bewerkt het stuk in MuseScore en slaat het op. Daarna zet een script de vaste
opmaak van de bibliotheek erop (dat heet normaliseren of layouten). Uit dat bestand
worden het plaatje voor de pagina en het bestand voor {{< begrip "coria" >}} gemaakt, door de
{{< begrip "ci" >}} zodra je je wijziging op GitHub zet.
{{< /niveau >}}

{{< niveau opties >}}
`.mscz` is de canonieke bron per catalogusleaf voor MuseScore-werk. Afgeleiden:
`{stam}.mscz.mxl` (Coria; maakt `fix` op je pc met MuseScore). Een `.mscz.svg` bestaat niet meer. Bewerkvorm voor
tekst: `{stam}.mscz.mvsa` (niet ongewijzigd in de catalogus). Pijplijn:
[Basispartituur](../werktrajecten/basispartituur/).
{{< /niveau >}}

## Wat wil je doen?

| Ik wil... | Ga naar |
| --- | --- |
| Een `.mscz` maken of wijzigen, en opnieuw normaliseren | [Maken en wijzigen](maken-en-wijzigen/) |
| Een MuseScore-bestand of partituur van elders in de bibliotheek krijgen | [Binnenhalen](binnenhalen/) |
| Er een plaatje, MusicXML, audio of een tekstvorm van maken | [Omzetten](omzetten/) |
| Het stuk in de catalogus en de koormap zetten | [Opnemen en publiceren](opnemen-en-publiceren/) |
| Een melding of banner begrijpen | [Als het misgaat](als-het-misgaat/) |
| Een commando, optie of term opzoeken | [Naslag](naslag/) |

## Uitgebreide stappen

De bestaande, volledige instructie voor een basispartituur, in volgorde:

| Stap | Pagina |
| --- | --- |
| 1 | [Ruw materiaal binnenhalen](ruw-materiaal-binnenhalen/) |
| 2 | [Opkuisen](opkuisen/) |
| 3 | [Standaard-.mscz maken](standaard-mscz/) |
| 4 | [Reviewen en opnieuw normaliseren](reviewen/) |
| 5 | [Coria-.mxl en SVG maken](pdf-en-coria/) |
| 6 | [Afgeleiden bijwerken](afgeleiden/) |
| 7 | [Print-.mscz (koormap-vel)](print-mscz/) |

Die pagina's staan hier nog op hun oude plek in de volgorde; de pagina's hierboven zijn de nieuwe
ingang. Pijplijn (waartoe, CI, commando's): werktraject [Basispartituur](../werktrajecten/basispartituur/).

## Wanneer wel en wanneer niet

| Wel `.mscz` | Niet `.mscz` |
| --- | --- |
| Meerstemmig stuk dat je in MuseScore wilt opmaken | Eenstemmige tekst met melodie als tekstbestand: [VSA](../vsa/) |
| Een MuseScore-bestand van elders dat je wilt overnemen | Meerstemmig als tekst onderhouden: [mvsa](../mvsa/) |
| | Een blad dat je helemaal zelf opmaakt: [Handmatig](../handmatig/) |

{{< navbuttons "Maken en wijzigen|/handleiding/mscz/maken-en-wijzigen/" "Naslag|/handleiding/mscz/naslag/" >}}

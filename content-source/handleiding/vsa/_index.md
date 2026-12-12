---
title: "VSA"
linkTitle: "VSA"
weight: 30
nav_sort: weight
---

**VSA** is de [notatie](naslag/#notatie) voor tekst-plus-melodie in een gewoon tekstbestand
(extensie `.vsa`): eenstemmig, zoals een antifoon, communievers of tropaar.
Meerstemmig werk houd je bij als [mvsa](../mvsa/).

Deze sectie gaat ervan uit dat je in de map `bibliotheek` op je pc werkt
([Wat heb je nodig](../start/wat-heb-je-nodig/)) en dat je `.vsa`-bestanden in de
{{< begrip "catalogus" >}} staan, in `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`.
Komt je bestand van elders, begin dan bij [Binnenhalen](binnenhalen/).

{{< niveau stap >}}
Je typt de gezongen tekst met een paar tekens voor de melodie in een tekstbestand.
Het programma maakt er een plaatje van voor op de pagina, en (bij een tropaar of
kondak) ook een meerstemmige schets om mee te oefenen. Zo'n bestand maak je niet
helemaal zelf: je begint met een kopie van een bestaand voorbeeld.
{{< /niveau >}}

{{< niveau opties >}}
`.vsa` is de canonieke bron per catalogusleaf voor eenstemmige notatie. Afgeleiden:
`{stam}.vsa.svg`, `{stam}.vsa.mvsa` (met zetting) en wat daaruit volgt. `check`
controleert ze; `products --kinds vsa` schrijft ze. Pijplijn:
[VSA -> SVG en zetting](../werktrajecten/vsa/).
{{< /niveau >}}

## Wat wil je doen?

| Ik wil... | Ga naar |
| --- | --- |
| Een `.vsa` maken of wijzigen | [Maken en wijzigen](maken-en-wijzigen/) |
| Een `.vsa` of tekst van elders in de bibliotheek krijgen | [Binnenhalen](binnenhalen/) |
| Er een plaatje, audio, MusicXML of een meerstemmige schets van maken | [Omzetten](omzetten/) |
| Een tropaar op toon 4 meerstemmig maken | [Template SATB](template-satb/) |
| Het stuk in de catalogus en de koormap zetten | [Opnemen en publiceren](opnemen-en-publiceren/) |
| Een melding of banner begrijpen | [Als het misgaat](als-het-misgaat/) |
| Een teken, sleutel of commando opzoeken | [Naslag](naslag/) |

## Wanneer wel en wanneer niet

| Wel `.vsa` | Niet `.vsa` |
| --- | --- |
| Eenstemmige tekst op een bekende melodie | Vierstemmig blad: [mvsa](../mvsa/) of [MuseScore](../mscz/) |
| Je wilt de tekst als tekstbestand onderhouden | Een blad dat je helemaal zelf opmaakt: [Handmatig](../handmatig/) |

Pijplijn (waartoe, CI, commando's): werktraject
[VSA -> SVG en zetting](../werktrajecten/vsa/). Alle omzettingen tussen
bestandsvormen: [Omzetten: van-naar](../omzetten/).

{{< cue >}}
- Antifoon / eenstemmig: `.vsa` in de catalogus, zie [maken en wijzigen](maken-en-wijzigen/).
- Tropaar toon 4, meerstemmig blad: `.vsa` met `template: tropaar-toon-4`, zie [template SATB](template-satb/).
- Valideren: `vsa validate pad\naar\bestand.vsa`
{{< /cue >}}

{{< navbuttons "Maken en wijzigen|/handleiding/vsa/maken-en-wijzigen/" "Naslag|/handleiding/vsa/naslag/" >}}

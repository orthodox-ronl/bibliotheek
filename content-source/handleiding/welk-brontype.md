---
title: "Welk brontype?"
linkTitle: "Welk brontype?"
weight: 5
---

# Welk brontype?

Een **brontype** is de soort bestand waarin je het zangstuk bijhoudt. Het
bestand dat je zelf bewerkt is de **bron**; alles wat de scripts eruit maken
(plaatje, PDF, afspeelbestand) is een **afgeleide**. Zie
[Publicatiecontrole](../start/publicatiecontrole/) voor de naamregels.

{{< niveau stap >}}
1. Kijk in de tabel hieronder wat je **hebt** of wat je wilt **maken**.
2. Klik op de sectie in de laatste kolom en volg de pagina's in volgorde.
3. Weet je niet zeker wat je hebt? Kijk naar de bestandsnaam: de letters
   achter de laatste punt zijn de extensie (`.vsa`, `.mvsa`, `.mscz`, ...).
{{< /niveau >}}

{{< niveau opties >}}
Een catalogusleaf heeft **een canonieke notatiebron** (zie
`docs/catalogus-notatiebron.md` in de repository-map `bibliotheek`). Welke
bron je kiest bepaalt welke producten de pijplijn ervan maakt. De
brontypen sluiten elkaar niet uit in de werkbank (je kunt een `.mscz`
importeren naar `.mvsa`), maar per leaf blijft het een bron.
{{< /niveau >}}

## Wat heb je, of wat wil je?

| Je hebt / je wilt | Brontype | Sectie |
| --- | --- | --- |
| Tekst met een eenstemmige melodie die je zelf typt (antifoon, communievers, tropaar) | `.vsa` | [VSA](../vsa/) |
| Een meerstemmig stuk (L + sopraan, alt, tenor, bas) dat je als tekst wilt onderhouden | `.mvsa` | [mvsa](../mvsa/) |
| Een MuseScore-bestand, of een Capella- of VOW-partituur die je wilt omzetten | `.mscz` | [MuseScore](../mscz/) |
| Een MusicXML-bestand uit een ander programma | `.mxl` / `.musicxml` | [MusicXML](../mxl/) |
| Een blad dat je helemaal zelf opmaakt en als PDF aanlevert | `.mscz` met `manueel: true` | [Handmatig](../handmatig/) |
| Een liturgische tekst of dialoog (geen muziek) | `.tekstblad.md` | [Tekstblad](../tekstblad/) |

Een afgeleide zoals `.svg`, `.pdf`, `.mp3`, `.mxl` in de catalogus bewerk je
niet zelf: die maakt `scripts\products.cmd` (of de CI). Wil je weten welke
omzettingen er bestaan: [Omzetten: van-naar](../omzetten/).

{{< navbuttons "Omzetten van-naar|/handleiding/omzetten/" "Handleiding|/handleiding/" >}}

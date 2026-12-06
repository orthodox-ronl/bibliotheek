---
title: "Tekstblad"
linkTitle: "Tekstblad"
weight: 35
---

# Tekstblad

Een **{{< begrip "tekstblad" >}}** is een blad met liturgische tekst of een dialoog (bijvoorbeeld de ustav met de diaken), met eventueel korte stukjes notatie
ertussen. Je schrijft het als `{stam}.tekstblad.md`. Daaruit komen een schermweergave en een A4-PDF om te downloaden.

Deze sectie gaat ervan uit dat je in de map `bibliotheek` op je pc werkt ([Wat heb je nodig](../start/wat-heb-je-nodig/)) en dat het tekstblad in de
{{< begrip "catalogus" >}} staat, in `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`.

{{< niveau stap >}}
Je typt de tekst in een gewoon tekstbestand. Staat er een stukje notatie in, dan tekent een script dat voor het scherm. De PDF om te printen maak je met een ander script.
{{< /niveau >}}

{{< niveau opties >}}
Bron `{stam}.tekstblad.md` (nooit een Hugo-pagina: `build: render: never`, `list: never`). Producten: `{stam}.tekstblad.scherm.html` en `…-block-N.svg` bij
blokken `::: vsa-notatie`; `index.md.pdf` voor het download-icoon. Werktraject: [Tekstblad](../werktrajecten/tekstblad/).
{{< /niveau >}}

## Wat wil je doen?

| Ik wil... | Ga naar |
| --- | --- |
| Een tekstblad schrijven of wijzigen | [Maken en wijzigen](maken-en-wijzigen/) |
| Een bestaande tekst van elders omzetten | [Binnenhalen](binnenhalen/) |
| Er een PDF of schermvorm van maken | [Omzetten](omzetten/) |
| Het in de catalogus en koormap zetten | [Opnemen en publiceren](opnemen-en-publiceren/) |
| Een melding begrijpen | [Als het misgaat](als-het-misgaat/) |
| Opties opzoeken | [Naslag](naslag/) |

## Wanneer wel en wanneer niet

| Wel tekstblad | Niet tekstblad |
| --- | --- |
| Ustav, dialoog, liturgisch proza met korte [VSA](../vsa/)-regels | Meerstemmig stuk: [MuseScore](../mscz/) of [mvsa](../mvsa/) |
| Tekst die je als A4-blad wilt downloaden | Alleen schermtekst op een gewone pagina |

{{< navbuttons "Maken en wijzigen|/handleiding/tekstblad/maken-en-wijzigen/" "Naslag|/handleiding/tekstblad/naslag/" >}}

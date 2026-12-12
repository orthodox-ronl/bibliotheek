---
title: "Tekstblad omzetten"
linkTitle: "Omzetten"
weight: 25
---

# Tekstblad omzetten

**Wat je nu doet:** uit een tekstblad de schermvorm en de PDF laten maken. Totaaloverzicht: [Omzetten: van-naar](../../omzetten/#handmatig-en-tekstblad).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt en het tekstblad in de catalogus staat ([Maken en wijzigen](../maken-en-wijzigen/)).

{{< niveau stap >}}
| Je wilt... | Commando |
| --- | --- |
| De schermweergave met notatie | `scripts\products.cmd --kinds tekstblad <map>` |
| Een PDF om te downloaden of printen | `scripts\pdf.cmd <map>` (de blad-PDF van de site bouwt de Pages-bouw) |

Leg het tekstblad samen met de nieuwe `.tekstblad.scherm.html` en SVG's vast ({{< begrip "commit" >}}).
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Door | Opmerking |
| --- | --- | --- |
| `{stam}.tekstblad.scherm.html` en `…-block-N.svg` | `products --kinds tekstblad` | Alleen als er `::: vsa-notatie` in staat; `--force` overschrijft |
| {{< formaat "pdf" "index.md.pdf" >}} | `scripts\pdf.cmd`; op de site de Pages-bouw | Niet in git |
| Coria | Niet uit dit spoor | |
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/tekstblad/binnenhalen/" "Opnemen en publiceren|/handleiding/tekstblad/opnemen-en-publiceren/" >}}

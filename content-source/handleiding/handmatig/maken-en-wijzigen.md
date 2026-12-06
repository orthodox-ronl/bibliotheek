---
title: "Handmatig blad maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
---

# Handmatig blad maken en wijzigen

**Wat je nu doet:** een blad zelf opmaken en de PDF zelf exporteren.

**Dit gaat ervan uit dat** je MuseScore **4** hebt, in de map `bibliotheek` op je pc werkt en dat het blad in de catalogus staat, in
`content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` ([Binnenhalen](../binnenhalen/)).

{{< niveau stap >}}
1. Open `<stam>.mscz` in MuseScore 4 en maak het blad zoals je het wilt hebben. Sla op.
2. Exporteer de PDF zelf: Bestand, Exporteren, PDF, met de naam `<stam>.mscz.pdf` in dezelfde map.
3. Zorg dat op de catalogus-`index.md` `manueel: true` staat (zie [Opnemen en publiceren](../opnemen-en-publiceren/)).
4. Draai **geen** `scripts\layout.cmd` en **geen** `products --kinds mscz` op dit blad.
{{< /niveau >}}

{{< niveau opties >}}
| Wat | Regel |
| --- | --- |
| Bestandsnaam bron | `{stam}.mscz` (nieuw) of `{stam}.print.mscz` (legacy) |
| PDF | `{stam}.mscz.pdf` (nieuw), `{stam}.print.pdf` of `{stam}.pdf` (legacy) |
| Coria-`.mxl` of `.vsa` | Alleen als je ze zelf neerzet en bijhoudt |
| Niet doen | `layout` op `.print.mscz`; hernoemen naar een gewoon `.mscz` terwijl `manueel` staat |
| `products --kinds vsa` | Slaat de map over bij `manueel: true` |
{{< /niveau >}}

**Klaar als:** de bron en de PDF in de catalogusmap staan en `manueel: true` op de `index.md` staat.

{{< navbuttons "Handmatig|/handleiding/handmatig/" "Binnenhalen|/handleiding/handmatig/binnenhalen/" >}}

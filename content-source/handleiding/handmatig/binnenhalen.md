---
title: "Handmatig blad binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# Handmatig blad binnenhalen

**Wat je nu doet:** een kant-en-klaar blad (MuseScore-bestand en PDF) van elders in de catalogus krijgen. Het maakt niet uit waar het vandaan komt.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), en het
{{< begrip "doel-id" >}} weet.

{{< niveau stap >}}
1. Zet het bestand in `content-source\input\<herkomst>\` ({{< begrip "werkbank" >}}), zonder spaties in de naam als je het gaat opnemen.
2. `scripts\update-werkvoorraad.cmd` en doel-id invullen in `input\werkvoorraad.md`.
3. Neem het op met `scripts\bieb.cmd accepteer`. Heet het bestand `*.print.mscz`, dan zet dat commando `manueel: true` zelf.
4. Ga door bij [Opnemen en publiceren](../opnemen-en-publiceren/).
{{< /niveau >}}

{{< niveau opties >}}
- Een gewoon `.mscz` dat je toch handmatig wilt houden: zet zelf `manueel: true` op de `index.md` voordat `check` het als basispartituur beoordeelt.
- Alleen een PDF? Dan is er geen bron; zie [Opnemen en publiceren](../opnemen-en-publiceren/) over een blad zonder bron.
- Zware opkuis hoort niet bij handmatig; wil je dat, kies dan [MuseScore](../../mscz/binnenhalen/).
{{< /niveau >}}

{{< navbuttons "Maken en wijzigen|/handleiding/handmatig/maken-en-wijzigen/" "Omzetten|/handleiding/handmatig/omzetten/" >}}

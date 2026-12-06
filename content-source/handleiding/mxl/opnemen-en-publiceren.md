---
title: "MusicXML opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# MusicXML opnemen en publiceren

**Wat je nu doet:** begrijpen wat er van een MusicXML-bestand in de catalogus terechtkomt.

**Dit gaat ervan uit dat** je een bron hebt gemaakt volgens [Omzetten](../omzetten/) en in de map `bibliotheek` werkt.

{{< niveau stap >}}
Een MusicXML-bestand zelf zet je **niet** in de catalogus als bron. Je neemt de bron op die eruit is gekomen: een [MuseScore-bestand](../../mscz/opnemen-en-publiceren/) of een [`.mvsa`](../../mvsa/opnemen-en-publiceren/). Het `.mxl` voor {{< begrip "coria" >}} wordt daarvan afgeleid; je ziet het in de catalogus als `{stam}.mscz.mxl` of `{stam}.mvsa.mxl`.
{{< /niveau >}}

{{< niveau opties >}}
- Het origineel blijft in de werkbank (`input\<herkomst>\`); `content-source\input` verder ongemoeid laten.
- `{stam}.mscz.mxl` maakt de {{< begrip "ci" >}}; `{stam}.mvsa.mxl` lokaal met `products --kinds mvsa`.
- Herkomststempel: `vsa-partituur-sha256` / `vsa-source-sha256` bij het product; zie [Publicatiecontrole](../../start/publicatiecontrole/).
- Een `.mxl` zonder passende bron laat `check` als verweesd zien.
{{< /niveau >}}

{{< navbuttons "Omzetten|/handleiding/mxl/omzetten/" "Als het misgaat|/handleiding/mxl/als-het-misgaat/" >}}

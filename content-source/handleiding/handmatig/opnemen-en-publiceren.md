---
title: "Handmatig blad opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# Handmatig blad opnemen en publiceren

**Wat je nu doet:** het blad in de {{< begrip "catalogus" >}} en de koormap zetten.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, en dat bron en PDF klaar zijn ([Maken en wijzigen](../maken-en-wijzigen/)).

{{< niveau stap >}}
1. Neem het op: `scripts\bieb.cmd accepteer` ([Opnemen](../../werktrajecten/opnemen-in-catalogus/)).
2. Op de catalogus-`index.md` staat `manueel: true`. De pagina toont dan een gele beheerdersmelding; dat is goed.
3. Zet in de koormap de shortcode `bieb` met het catalogus-id ([Catalogus en koormap](../../publiceren/1-bladermap/)).
4. `scripts\check.cmd --strict`. De publicatiecontrole slaat deze map over.
5. Leg alles vast ({{< begrip "commit" >}}) en zet het op GitHub.
{{< /niveau >}}

{{< niveau opties >}}
- Controle: de catalogusmap bevat het bron-`.mscz` (of `*.print.mscz`) en de PDF; `check` mag niet klagen over ontbrekende automatische Coria.
- Alleen een PDF zonder bron: kan, maar heeft geen herkomst; leg dat vast in de `index.md`.
- Naar `main` alleen met uitdrukkelijk akkoord.
{{< /niveau >}}

{{< navbuttons "Omzetten|/handleiding/handmatig/omzetten/" "Als het misgaat|/handleiding/handmatig/als-het-misgaat/" >}}

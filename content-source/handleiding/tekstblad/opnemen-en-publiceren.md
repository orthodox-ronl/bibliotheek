---
title: "Tekstblad opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# Tekstblad opnemen en publiceren

**Wat je nu doet:** het tekstblad in de {{< begrip "catalogus" >}} en de koormap zetten.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt en het tekstblad klaar is ([Maken en wijzigen](../maken-en-wijzigen/)).

{{< niveau stap >}}
1. Zet in de koormap de shortcode `bieb` met het catalogus-id ([Catalogus en koormap](../../publiceren/1-bladermap/)). Koorleden zien de tekst via `bieb` en downloaden via het download-icoon.
2. `scripts\products.cmd --kinds tekstblad <map>` en eventueel `scripts\pdf.cmd <map>` om te controleren.
3. `scripts\check.cmd --strict`.
4. Leg het tekstblad samen met `.tekstblad.scherm.html` en de SVG's vast ({{< begrip "commit" >}}); `index.md.pdf` niet.
{{< /niveau >}}

{{< niveau opties >}}
- De bron heeft `build: render: never` en `list: never`; anders wordt hij een Hugo-pagina.
- Schermweergave en notatie kloppen als de scherm-HTML bij de bron past; Hugo waarschuwt als `.tekstblad.scherm.html` ontbreekt.
- Geen verplichte `.tekstblad.pdf` meer; de PDF komt van de Pages-bouw.
- Naar `main` alleen met uitdrukkelijk akkoord.
{{< /niveau >}}

{{< navbuttons "Omzetten|/handleiding/tekstblad/omzetten/" "Als het misgaat|/handleiding/tekstblad/als-het-misgaat/" >}}

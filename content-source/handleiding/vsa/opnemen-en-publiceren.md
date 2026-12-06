---
title: "VSA opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# VSA opnemen en publiceren

**Wat je nu doet:** van {{< begrip "werkbank" >}} naar {{< begrip "catalogus" >}} en koormap. Dit is de korte weg voor een
`.vsa`; de volledige uitleg staat onder [Publiceren](../../publiceren/) en
[Levenscyclus](../../start/levenscyclus/).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), dat je `.vsa` in de werkbank staat en dat het
{{< begrip "doel-id" >}} bekend is (zie [Binnenhalen](../binnenhalen/)). Staat het al in de
catalogus, begin dan bij stap 3.

{{< niveau stap >}}
1. `vsa validate pad\naar\bestand.vsa` is stil.
2. Neem het op in de catalogus: `scripts\bieb.cmd accepteer` (zie [Opnemen](../../werktrajecten/opnemen-in-catalogus/)).
3. `scripts\products.cmd --kinds vsa` op de catalogusmap.
4. `scripts\check.cmd --strict` is groen.
5. Leg het `.vsa` vast ({{< begrip "commit" >}}) **samen met** de bestanden die `products` erbij schreef.
6. Koormap-slot: zelfde `id` in de slotpagina; zie [Catalogus en koormap](../../publiceren/1-bladermap/).
{{< /niveau >}}

{{< niveau opties >}}
- `publicatiestatus` en `automatische_inhoud` staan op de catalogus-`index.md`; `manueel: true`
  slaat de automatische VSA-producten over ([Handmatig](../../handmatig/)).
- `gebreken: true` markeert een bekend gebrek (rode stempel); dat is iets anders dan `manueel`.
- De {{< begrip "ci" >}} controleert de producten (`check_vsa_products.py`); ze worden niet door CI geschreven.
- Naar `main` gaat een wijziging alleen met uitdrukkelijk akkoord; `development` mag via auto-merge.
{{< /niveau >}}

**Klaar als:** `check --strict` groen en de preview toont het plaatje en het tip-icoon bij Oefenen.

{{< navbuttons "Omzetten|/handleiding/vsa/omzetten/" "Als het misgaat|/handleiding/vsa/als-het-misgaat/" >}}

---
title: "VSA opnemen en publiceren"
linkTitle: "Opnemen en publiceren"
weight: 35
---

# VSA opnemen en publiceren

**Wat je nu doet:** van werkbank naar catalogus en koormap. Dit is de korte weg voor een
`.vsa`; de volledige uitleg staat onder [Publiceren](../../publiceren/) en
[Levenscyclus](../../start/levenscyclus/).

{{< niveau stap >}}
1. `vsa validate pad\naar\bestand.vsa` is stil.
2. Neem het op in de catalogus: `scripts\bieb.cmd accepteer` (zie [Opnemen](../../werktrajecten/opnemen-in-catalogus/)).
3. `scripts\products.cmd --kinds vsa` op de catalogusmap.
4. `scripts\check.cmd --strict` is groen.
5. Commit het `.vsa` **samen met** de bestanden die `products` erbij schreef.
6. Koormap-slot: zelfde `id` in de slotpagina; zie [Catalogus en koormap](../../publiceren/1-bladermap/).
{{< /niveau >}}

{{< niveau opties >}}
- `publicatiestatus` en `automatische_inhoud` staan op de catalogus-`index.md`; `manueel: true`
  slaat de automatische VSA-producten over ([Handmatig](../../handmatig/)).
- `gebreken: true` markeert een bekend gebrek (rode stempel); dat is iets anders dan `manueel`.
- CI controleert de producten (`check_vsa_products.py`); ze worden niet door CI geschreven.
- Naar `main` gaat een wijziging alleen met uitdrukkelijk akkoord; `development` mag via auto-merge.
{{< /niveau >}}

**Klaar als:** `check --strict` groen en de preview toont het plaatje en het tip-icoon bij Oefenen.

{{< navbuttons "Omzetten|/handleiding/vsa/omzetten/" "Als het misgaat|/handleiding/vsa/als-het-misgaat/" >}}

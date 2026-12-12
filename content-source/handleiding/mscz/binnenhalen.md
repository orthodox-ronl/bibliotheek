---
title: ".mscz binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# .mscz binnenhalen

**Wat je nu doet:** een MuseScore-bestand of een partituur uit een ander programma, die je van elders hebt,
geschikt maken voor de bibliotheek. Het maakt niet uit waar het vandaan komt: van jezelf, van een andere
parochie, van een site, uit een andere repository of uit een ander notatieprogramma.

**Dit gaat ervan uit dat** je MuseScore **4** hebt en in de map `bibliotheek` op je pc werkt
([Wat heb je nodig](../../start/wat-heb-je-nodig/)), en dat je weet welk stuk het wordt (het {{< begrip "doel-id" >}}).

{{< niveau stap >}}
1. Zet het bestand in `content-source\input\<herkomst>\` (of eerst in `_inbox\`). Dat is de {{< begrip "werkbank" >}}.
   Kies als `<herkomst>` de map die bij je bestand past (bijvoorbeeld `musescore` of `musicxml`). Laat de
   originele bestandsnaam staan; spaties mogen hier.
2. Draai in het opdrachtvenster, in de map `bibliotheek`:

   ```cmd
   scripts\update-werkvoorraad.cmd
   ```

   Open `input\werkvoorraad.md` en vul bij jouw bestand het doel-id in als die kolom leeg is. Niet raden:
   vraag het als je het niet weet.
3. Wat nu? Dat hangt af van wat je hebt:
   - Een **MuseScore-bestand (`.mscz`)**: open het in MuseScore, controleer stemmen en lettergrepen, en zet de
     opmaak erop met `scripts\layout.cmd` ([Maken en wijzigen](../maken-en-wijzigen/)).
   - Een bestand uit een **ander programma**: exporteer het daar als MusicXML (`.mxl` of `.musicxml`) en volg
     [MusicXML](../../mxl/); dat leidt naar een `.mscz`.
4. Klaar? Dan [opnemen en publiceren](../opnemen-en-publiceren/).
{{< /niveau >}}

{{< niveau opties >}}
| Herkomst | Aanpak |
| --- | --- |
| `.mscz` van jezelf of van een site | Naar `input\musescore\`; controleren in MuseScore 4; `scripts\layout.cmd` (zonder `-o` in-place op de kopie in `_werk`) |
| `.mscz` uit een andere repository | Idem; let op bronvermelding en rechten: `--bron` zet de bron in de colofon |
| MusicXML (`.mxl`/`.musicxml`) uit welk programma ook | Naar `input\musicxml\`; `scripts\opkuisen.cmd` bepaalt zelf de herkomst en past de passende herstelregels toe (`--analyze` toont alleen wat het ziet); daarna `scripts\layout.cmd bestand.mxl -o ...\STAM.mscz` |
| Een eigen ruwe herkomst (bijvoorbeeld een map `capella` of `vow`) | De mapnaam in `input\` is de herkomst; de scripts bepalen de soort vooral aan de inhoud; de mapnaam telt zwak mee |
| Alleen een PDF of scan | Geen bron: neem de partituur over in MuseScore of als [VSA](../../vsa/); de PDF bewaar je in `input\pdf\` |
| `.mscz` met een bijbehorende `.mvsa` | `scripts\import-mvsa.cmd` en [mvsa](../../mvsa/) |

Tussenwerk hoort in `input\_werk\<stam>\` (niet in git); de oorspronkelijke bestanden blijven ongewijzigd staan.
`content-source\input` zelf blijft ongemoeid tenzij je er bewust werk afmaakt. Volledige stappen:
[Binnenhalen (uitgebreid)](../ruw-materiaal-binnenhalen/), [Opkuisen](../opkuisen/),
[Standaard-.mscz maken](../standaard-mscz/).
{{< /niveau >}}

**Klaar als:** het bestand in de werkvoorraad staat met een doel-id en je er een genormaliseerd `.mscz` van hebt.

{{< navbuttons "Maken en wijzigen|/handleiding/mscz/maken-en-wijzigen/" "Omzetten|/handleiding/mscz/omzetten/" >}}

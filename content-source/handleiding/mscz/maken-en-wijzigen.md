---
title: ".mscz maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
---

# .mscz maken en wijzigen

**Wat je nu doet:** een {{< begrip "basispartituur" >}} in MuseScore bewerken en de vaste opmaak van de
bibliotheek erop zetten.

**Dit gaat ervan uit dat** je MuseScore **4** hebt (niet 3), in de map `bibliotheek` op je pc werkt, in het
opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), en dat het `.mscz` in de catalogus staat, in
`content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`. Heb je zo'n bestand nog niet, of komt het van
elders: [Binnenhalen](../binnenhalen/).

{{< niveau stap >}}
1. Open het `.mscz` in MuseScore 4. Corrigeer noten, tekst, herhalingen en stemmen. Sla op (Ctrl+S).
   Exporteer **niet** naar MusicXML om daarna weer in te lezen: dat gooit de opmaak weg.
2. Zet de vaste opmaak erop ({{< begrip "mscz" "normaliseren" >}}, in gewone taal *layouten*), in het opdrachtvenster:

   ```cmd
   scripts\layout.cmd content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\<stam>.mscz
   ```

3. Open het bestand nog eens in MuseScore en kijk of het klopt. Herhaal 1 en 2 zo nodig.
   Na **elke** wijziging in MuseScore draai je stap 2 opnieuw.
4. Klaar? Dan [opnemen en publiceren](../opnemen-en-publiceren/). Het plaatje en het Coria-bestand maakt
   de {{< begrip "ci" >}} voor je.
{{< /niveau >}}

{{< niveau opties >}}
| Doel | Gereedschap | Opmerking |
| --- | --- | --- |
| Opmaak toepassen (A4, fonts, reciteertoon, copyright, colofon) | `scripts\layout.cmd` (tooling: `mscz normalize`) | Wijzigt een `.mscz` in-place zonder `-o`; opnieuw draaien mag |
| Een map in een keer | `scripts\layout.cmd <map>` | Vraagt bevestiging met geschatte duur, `-y` slaat dat over; `*.print.mscz` wordt overgeslagen |
| Catalogus-id in het colofon | `--id zangstuk/variant/uitvoeringsvorm` | Anders afgeleid uit het pad onder `catalogus\` (alleen bij een bron) |
| Bronvermelding | `--bron "Liturgikon, p.58"` | Zonder vlag uit `bron.uitgangspunt` van een `.vsa`/`.mvsa` ernaast; korte namen: [Uitgave-bronnen](../../start/uitgave-bronnen/) |
| Controleren of `.mscz` en `.mvsa` bij elkaar passen | `mscz compare` | Voor wie ook een tekstvorm bijhoudt |
| Platte tekst voor zoeken | `mscz text` | |

Regels voor het bestand: bestandsnaam zonder spaties (publicatiestam); een naam die eindigt op `.print.mscz` is
een koormap-vel en wordt niet genormaliseerd ([Print-.mscz](../7-print-mscz/)); in een map met `manueel: true`
maak je zelf de afgeleiden ([Handmatig](../../handmatig/)). Alle opties en termen: [Naslag](../naslag/). Het
volledige stappenplan, met opkuisen en reviewen: [Standaard-.mscz maken](../3-standaard-mscz/) en
[Reviewen](../4-reviewen/).
{{< /niveau >}}

**Klaar als:** het bestand na `scripts\layout.cmd` in MuseScore klopt en je het opnieuw hebt genormaliseerd na je laatste wijziging.

{{< navbuttons "MuseScore|/handleiding/mscz/" "Binnenhalen|/handleiding/mscz/binnenhalen/" >}}

---
title: "VSA binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# VSA binnenhalen

**Wat je nu doet:** een `.vsa` (of de tekst en melodie daarvoor) die je van elders
hebt, geschikt maken voor de bibliotheek.

{{< niveau stap >}}
1. Zet het bestand in `content-source\input\vsa\` (of eerst in `_inbox\`). Laat de
   originele bestandsnaam staan; spaties mogen hier.
2. Draai in het opdrachtvenster, in de map `bibliotheek`:

   ```cmd
   scripts\update-werkvoorraad.cmd
   ```

   Open daarna `input\werkvoorraad.md` en vul bij jouw bestand het **doel-id** in
   als die kolom leeg is. Niet raden: vraag het als je het niet weet.
3. Controleer of de notatie klopt:

   ```cmd
   vsa validate content-source\input\vsa\jouw-bestand.vsa
   ```

   Geen uitvoer betekent dat het goed is. Staat er een melding, dan zit de fout in
   de gezongen tekst of de tekens, op de regel die de melding noemt. Verbeter dat
   bestand en draai het commando opnieuw.
4. Zet bovenaan `soort` en (bij een toon 1 t/m 8) `toon`; zie [Naslag](../naslag/#frontmatter).
5. Klaar? Dan neem je het op: [Opnemen en publiceren](../opnemen-en-publiceren/).

Heb je alleen **tekst** (uit een boek) en nog geen `.vsa`? Begin dan met een kopie van
een bestaand voorbeeld, zoals bij [Maken en wijzigen](../1-vsa-schrijven/).
{{< /niveau >}}

{{< niveau opties >}}
Waar het vandaan kan komen en wat je dan doet:

| Herkomst | Aanpak |
| --- | --- |
| Liturgische uitgave of koormap (tekst en melodie nog niet gezet) | Typ over in een kopie van een bestaand `.vsa`; zet `bron.uitgangspunt` (korte naam uit [Uitgave-bronnen](../../start/uitgave-bronnen/)) |
| `.vsa` uit een andere map of repo | Eerst naar `input\vsa\`; `vsa validate`; frontmatter naar het schema van [Naslag](../naslag/#frontmatter); `scripts\frontmatter-canoniek.cmd --check` |
| Een `::: vsa-notatie`-blok uit een Markdown-pagina | Inhoud van het blok in een eigen `.vsa`; de blokparameters (`do`, `mode`, `tempo`) worden platte sleutels bovenaan, zie [Naslag](../naslag/#frontmatter) (migratiekaart) |
| `.mvsa` met een melodiestem | `mvsa vsa --voice ID`: schrijft `.mvsa.vsa` (regels E1-E6); controleer het resultaat met `vsa validate` |
| Bewerkvorm uit `.mscz` of `.mxl` | Via `.mvsa`: `mscz mvsa` of `mxl mvsa`, daarna `mvsa vsa`; zie [mvsa](../../mvsa/) |

Opruimen voor opname:

1. `vsa validate` (syntaxis, toonhoogtemarkeringen, lettergrepen tegen `data\syllable_dictionary.nl.txt`).
   Onbekende woorden: de woordenlijst wordt alleen na goedkeuring aangevuld.
2. `vsa kuiser` of afzonderlijk `vsa syllabify`, `vsa taal`, `vsa zoektekst`.
3. `scripts\frontmatter-canoniek.cmd --check`: lege en onbekende sleutels weg; `soort` en `toon` aanwezig.
4. `scripts\opkuisen.cmd --analyze` meldt op een `.vsa` alleen het resultaat van `vsa validate`;
   automatische inhoudsfix voor `.vsa` bestaat niet, zie [opkuisen](../../scripts/opkuisen/).
5. Opnemen met `bieb accepteer`; zie [Opnemen](../../werktrajecten/opnemen-in-catalogus/).

`content-source\input` zelf blijft ongemoeid tenzij je er bewust werk afmaakt.
{{< /niveau >}}

**Klaar als:** `vsa validate` stil is, `soort` (en `toon`) erin staan en het doel-id vastligt.

{{< navbuttons "Maken en wijzigen|/handleiding/vsa/1-vsa-schrijven/" "Omzetten|/handleiding/vsa/omzetten/" >}}
